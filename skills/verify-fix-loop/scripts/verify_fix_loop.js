// Claude Code `Workflow` port of verify_fix_loop.py (which is for agy).
// Keep the stages, verifiers and fix-round cap of the two files in step.
// A workflow script has no shell or filesystem, so agents run every git command.

export const meta = {
  name: 'verify-fix-loop',
  description: 'Verify a committed change with fresh agents and fix Critical/High findings',
  phases: [
    { title: 'Preflight' },
    { title: 'Baseline' },
    { title: 'Verify' },
    { title: 'Fix' },
  ],
}

const VERIFIERS = ['code-review', 'property-based-testing', 'blast-radius', 'interrogate']
const MAX_FIX_ROUNDS = 2
const SEVERITIES = ['Critical', 'High', 'Medium', 'Low']

const obj = (properties, required = Object.keys(properties)) => ({ type: 'object', properties, required })
const str = { type: 'string' }
const bool = { type: 'boolean' }
const list = items => ({ type: 'array', items })

const PREFLIGHT = obj({
  repo_root: str,
  head: str,
  dirty_files: list(str),
  base_sha: str,
  changed_files: list(str),
  selected: list(obj({ verifier: { type: 'string', enum: VERIFIERS }, reason: str })),
})

// The baseline agent also reports the git state, so the fixer is never taken at its word.
const BASELINE = obj({
  passed: bool,
  commands: list(obj({ command: str, exit_code: { type: 'integer' }, summary: str })),
  failures: list(str),
  head: str,
  dirty_files: list(str),
  commit_1_is_ancestor: bool,
})

const REVIEW = obj(
  {
    passed: bool,
    summary: str,
    findings: list(obj({
      severity: { type: 'string', enum: SEVERITIES },
      title: str,
      location: str,
      details: str,
      evidence: str,
      is_rare_edge_case: bool,
      ok_to_ignore: bool,
      ignore_rationale: str,
    })),
    proposed_tests: list(obj({ path: str, content: str, summary: str })),
  },
  ['passed', 'summary', 'findings'],
)

const FIX = obj({ fixed: list(str), not_fixed: list(str), files_committed: list(str) })

// ── Arguments ──────────────────────────────────────────────────────────────
const opts = typeof args === 'string' ? JSON.parse(args) : args || {}
const force = opts.force_verifiers || []
const skip = opts.skip_verifiers || []
for (const name of [...force, ...skip]) {
  if (!VERIFIERS.includes(name)) throw new Error(`Unknown verifier: ${name}. Valid: ${VERIFIERS}`)
}
const clash = force.filter(name => skip.includes(name))
if (clash.length) throw new Error(`Both forced and skipped: ${clash}`)

const spec = opts.plan_summary
  ? `Spec / plan summary:\n${opts.plan_summary}`
  : 'No spec was given. Verify against repo docs, docstrings, types and the diff.'
const where = opts.repo
  ? `The repository is at ${opts.repo}. Run every command there.`
  : 'The repository is the current working directory.'
const skillFile = name => `~/.agents/skills/${name}/SKILL.md`

// ── Preflight and risk router ──────────────────────────────────────────────
phase('Preflight')
const pre = await agent(
  `${where} Read-only: change nothing.
1. repo_root: \`git rev-parse --show-toplevel\`. head: \`git rev-parse HEAD\`.
2. dirty_files: every line of \`git status --porcelain\`.
3. base_sha: ${opts.base_ref
    ? `\`git rev-parse --verify --end-of-options "${opts.base_ref}"\` (return an empty string if it fails).`
    : 'the merge-base of HEAD with the first of main, master, origin/main, origin/master whose merge-base differs from HEAD, else HEAD~1, else the empty tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904.'}
4. changed_files: \`git diff --name-only <base_sha>..HEAD\`.
5. selected: the verifiers to run on that diff, each with a one-line reason:
- code-review: always.
- property-based-testing: pure logic, transforms, parsers, validators, or math/ML utilities changed.
- blast-radius: shared configs, schemas, public APIs, checkpoints, or multi-module interfaces changed.
- interrogate: migrations/repo merges, auth/security/permissions, concurrency/state machines, data/ML splits or persistence schemas, or 10+ file refactors. Skip it for small leaf features, docs and UI tweaks.
${spec}`,
  { label: 'preflight + router', phase: 'Preflight', schema: PREFLIGHT, effort: 'low' },
)
if (!pre) throw new Error('Preflight agent did not finish.')

const commit1 = pre.head
if (pre.dirty_files.length) {
  return {
    status: 'ABORTED_DIRTY_WORKTREE',
    commit_1: commit1,
    dirty_files: pre.dirty_files.slice(0, 30),
    message: 'Commit the implementation as Commit 1 (and set other changes aside) before running the loop.',
  }
}
if (!pre.base_sha || !pre.changed_files.length) {
  return { status: 'ABORTED_EMPTY_DIFF', commit_1: commit1, base_sha: pre.base_sha }
}

const reasons = Object.fromEntries(pre.selected.map(s => [s.verifier, s.reason]))
reasons['code-review'] ??= 'Always required.'
for (const name of force) reasons[name] ??= 'Forced.'
for (const name of skip) delete reasons[name]
const selected = VERIFIERS.filter(name => name in reasons)
log(`${pre.changed_files.length} changed file(s). Verifiers: ${selected.join(', ') || 'none'}`)

// ── Agent helpers ──────────────────────────────────────────────────────────
let commit2 = null
let uncommitted = []
async function runBaseline(label) {
  const res = await agent(
    `${where} Run the ${label} baseline gate, following ${skillFile('verification-before-completion')}.
Detect the repo's build, lint, type check and tests from its config files. Scope them to what the diff
\`git diff ${pre.base_sha}..HEAD\` can affect. Run each fresh and never mask an exit code with a pipe.
passed is true only if every check you ran exits 0. Edit no files. Remove any caches or build output your
checks created. Then report head (\`git rev-parse HEAD\`), dirty_files (every line of \`git status --porcelain\`)
and whether \`git merge-base --is-ancestor ${commit1} HEAD\` succeeds.`,
    { label: `baseline (${label})`, phase: 'Baseline', schema: BASELINE },
  )
  if (res) {
    if (!res.commit_1_is_ancestor) throw new Error(`Commit 1 (${commit1}) was rewritten. Check git reflog.`)
    commit2 = res.head === commit1 ? null : res.head
    uncommitted = res.dirty_files
  }
  return res
}

function reviewPrompt(name, baseline, recheck) {
  const task = {
    'code-review': `Do a two-axis (Standards + Spec) code review following ${skillFile('code-review')}.
You are read-only. Check for dropped or stubbed requirements, weakened tests, correctness bugs and standards regressions.`,
    'blast-radius': `Do a blast-radius check following ${skillFile('blast-radius')}.
Find what the diff breaks outside the modified files and prove the key safety facts by running real code. Edit no repo files.`,
    'property-based-testing': `Do property-based testing following ${skillFile('property-based-testing')}.
Use the repo's existing library, or a self-contained randomized script. Add no dependencies.
Report real bugs as Critical/High. Return each passing test file worth keeping in proposed_tests (repo-relative path, full content).`,
    'interrogate': `Adversarially stress-test the change following ${skillFile('interrogate')}.
Report only findings reproduced by a failing command, with the command and its output in evidence.`,
  }[name]
  // The re-check replaces the task, so it has to restate each verifier's limits.
  const rules = {
    'code-review': 'You are read-only.',
    'blast-radius': 'Edit no repo files.',
    'property-based-testing': 'Add no dependencies.',
    'interrogate': 'Report only findings reproduced by a failing command, with the command and its output in evidence.',
  }[name]
  // After a fix, look only at what was raised and at the fix, not the whole change again.
  const scope = recheck
    ? `This is a re-check after a fix, not a new ${name} run. Do not repeat your full check.
1. Confirm each finding below is resolved, rerunning its evidence where it has any.
2. Check that the fix itself (\`git diff ${commit1}\`) broke nothing.
Report only findings that are still open or that the fix introduced.
${rules} The method is in ${skillFile(name)}.
Findings to re-check: ${JSON.stringify(recheck)}`
    : task
  const writes = name === 'property-based-testing' || name === 'interrogate'
  const isolation = writes
    ? `Work in your own worktree so other agents are not disturbed: \`git worktree add --detach <new temp dir> HEAD\`.
When done, delete only the files you created there, then run \`git worktree remove <that dir>\` without --force.\n`
    : ''
  return `${where}
${scope}
${isolation}Diff: \`git diff ${pre.base_sha}..HEAD\`
${spec}
Baseline results: ${JSON.stringify(baseline.commands)}
Bucket findings as Critical (broken/unsafe/blocking), High (major correctness or reliability), Medium (friction/drift) or Low (polish).
For each, set is_rare_edge_case (state the exact trigger in details), ok_to_ignore (false for Critical/High
correctness, security or data-loss bugs) and a one-line ignore_rationale.
passed is true only with no Critical or High findings. Never run \`git push\`.`
}

const isSerious = f => f.severity === 'Critical' || f.severity === 'High'
// A re-check is narrow, so it keeps the earlier Medium/Low findings and proposed tests.
const mergeRecheck = (before, after) => before ? {
  ...after,
  findings: [...before.findings.filter(f => !isSerious(f)), ...after.findings],
  proposed_tests: after.proposed_tests?.length ? after.proposed_tests : before.proposed_tests,
} : after

const results = {}
const unfinished = new Set()
async function verify(names, baseline, round, problems) {
  // A failure that names no serious finding leaves nothing to re-check: run it in full.
  const narrow = new Set(names.filter(name => round && results[name]?.findings.some(isSerious)))
  const outputs = await parallel(names.map(name => () => agent(
    reviewPrompt(name, baseline, narrow.has(name) ? problems.filter(p => p.verifier === name) : undefined),
    { label: round ? `${name} (round ${round})` : name, phase: 'Verify', schema: REVIEW },
  )))
  // A dead agent keeps its earlier findings: they are still open.
  names.forEach((name, i) => {
    if (outputs[i]) {
      results[name] = narrow.has(name) ? mergeRecheck(results[name], outputs[i]) : outputs[i]
      unfinished.delete(name)
    } else unfinished.add(name)
  })
}

const allFindings = () => Object.entries(results).flatMap(
  ([verifier, r]) => r.findings.map(f => ({ ...f, verifier })),
)
const bySeverity = () => Object.fromEntries(
  SEVERITIES.map(s => [s, allFindings().filter(f => f.severity === s)]),
)
// A verifier that says it failed but lists nothing serious still blocks.
const blocking = () => Object.entries(results).flatMap(([verifier, r]) => {
  const serious = r.findings.filter(f => f.severity === 'Critical' || f.severity === 'High')
  if (!serious.length && !r.passed) return [{ verifier, severity: 'High', title: 'Verifier failed', details: r.summary }]
  return serious.map(f => ({ ...f, verifier }))
})

const fixHistory = []
async function fix(round, problems, failures, tests) {
  const res = await agent(
    `${where} You are the fixer. Follow ${skillFile('systematic-debugging')} before changing code.
Fix every finding and baseline failure below, and add the proposed tests that are valid and passing.
Then commit only the files you changed. Commit 1 is ${commit1} and must never be amended:
if HEAD is ${commit1}, run \`git commit -m "fix: address verification findings"\`; otherwise \`git commit --amend --no-edit\`.
Never run \`git push\`.

Findings: ${JSON.stringify(problems)}
Baseline failures: ${JSON.stringify(failures)}
Proposed tests: ${JSON.stringify(tests)}`,
    { label: `fixer (round ${round})`, phase: 'Fix', schema: FIX },
  )
  fixHistory.push({ round, result: res })
  return res
}

// Proposed test paths come from a model: keep them inside the repo.
const safePath = path => path && !/^([\\/~]|[A-Za-z]:)/.test(path) &&
  !path.split(/[\\/]/).some(part => part === '..' || part === '.git')
const proposedTests = () => (results['property-based-testing']?.proposed_tests || []).filter(t => {
  if (safePath(t.path) && t.content) return true
  log(`Dropped invalid proposed test: ${t.path}`)
  return false
})

async function markEscalated() {
  if (!commit2) return
  await agent(
    `${where} If \`git rev-parse HEAD\` is ${commit2}, run
\`git commit --amend --only -m "wip: partial verification fixes (escalated)"\`. Otherwise do nothing. Never push.
Reply with the new HEAD sha only.`,
    { label: 'mark escalated commit', phase: 'Fix', effort: 'low' },
  ).then(reply => { commit2 = reply?.match(/\b[0-9a-f]{40}\b/)?.[0] || commit2 })
}

const report = (status, extra) => ({
  status,
  commit_1: commit1,
  commit_2: commit2,
  diff_command: commit2 ? `git diff ${commit1}..${commit2}` : null,
  uncommitted_files: uncommitted,
  base_sha: pre.base_sha,
  fix_history: fixHistory,
  ...extra,
})

// ── Stage 1: baseline gate ─────────────────────────────────────────────────
phase('Baseline')
let baseline = await runBaseline('initial')
if (baseline && !baseline.passed) {
  log('Baseline failed. Fixing before review.')
  await fix(0, [], baseline.failures, [])
  baseline = await runBaseline('post-fix')
}
if (!baseline) return report('INCOMPLETE', { message: 'Baseline agent did not finish.' })
if (!baseline.passed) {
  await markEscalated()
  return report('ESCALATED_BASELINE_FAILED', { final_baseline: baseline })
}

// ── Stage 3: parallel verification ─────────────────────────────────────────
phase('Verify')
await verify(selected, baseline)
const initial = bySeverity()

// ── Stage 4: fix loop ──────────────────────────────────────────────────────
let testsDone = false
let fixerDied = false
let unchecked = false // a fix no baseline run has looked at
for (let round = 1; round <= MAX_FIX_ROUNDS; round++) {
  const problems = blocking()
  const tests = testsDone ? [] : proposedTests()
  if (!problems.length && !tests.length && baseline.passed) break
  log(`Fix round ${round}: ${problems.length} Critical/High, ${tests.length} test file(s)`)
  const fixed = await fix(round, problems, baseline.passed ? [] : baseline.failures, tests)
  if (fixed) testsDone = true
  else fixerDied = true
  const next = await runBaseline(`round ${round}`)
  if (!next) {
    unchecked = true
    break
  }
  baseline = next
  const failing = [...new Set(problems.map(p => p.verifier))]
  if (failing.length) await verify(failing, baseline, round, problems)
}

// ── Report ─────────────────────────────────────────────────────────────────
// Worst first: open findings outrank an unfinished run.
let status = 'PASSED'
if (unfinished.size || unchecked || (fixerDied && !testsDone && proposedTests().length)) status = 'INCOMPLETE'
if (uncommitted.length) status = 'UNCOMMITTED_FIXES'
if (!baseline.passed) status = 'BASELINE_FAILED'
if (blocking().length) status = 'ESCALATED'
if (status === 'ESCALATED' || status === 'BASELINE_FAILED') await markEscalated()

return report(status, {
  verifiers_run: reasons,
  verifiers_unfinished: [...unfinished],
  verifiers_skipped: VERIFIERS.filter(name => !(name in reasons)),
  initial_findings_by_severity: initial,
  remaining_findings_by_severity: bySeverity(),
  final_baseline: baseline,
})
