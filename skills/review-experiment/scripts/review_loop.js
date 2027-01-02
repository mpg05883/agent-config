export const meta = {
  name: 'review-experiment-loop',
  description: 'Review an experiment and fix High findings and easy Mediums, at most 3 reviews',
  phases: [{ title: 'History' }, { title: 'Review' }, { title: 'Triage' }, { title: 'Fix' }, { title: 'Log' }],
}

// args: {name, stage: 'pre-run'|'post-run', worktree, results?, acceptHigh?: ['High 1'], reason?,
//   resetCount?: true once the user allows 3 more reviews}
// Returns {status: 'passed'|'stopped', reason, verdict, medium, rounds, table, logPath}.
// A Medium is fixed only in a High fix round, when triage finds it cheap and
// clear. It never starts a round or stops the loop; the rest are listed.
const MAX_REVIEWS = 3
const input = typeof args === 'string' ? JSON.parse(args) : args
const { name, stage, worktree, reason: waiverReason } = input || {}
const waived = (input && input.acceptHigh) || []
if (!name || !worktree || !['pre-run', 'post-run'].includes(stage)) {
  throw new Error('args need name, worktree and stage (pre-run or post-run)')
}
if (waived.length && !waiverReason) throw new Error('acceptHigh needs the user reason')

const launcher = '"$HOME/.agents/skills/review-experiment/scripts/review.py"'
// Post-run only: the directory under results/ that the next review must check.
let results = stage === 'post-run' ? input.results || '' : ''
let plan = '' // The registered plan, read from each review's receipt.
const strings = { type: 'array', items: { type: 'string' } }
const object = (properties) => ({
  type: 'object',
  properties,
  required: Object.keys(properties),
})

const REVIEW = object({
  exit_code: { type: 'integer' },
  report_path: { type: 'string' },
  verdict: { type: 'string' },
  findings: object({ Critical: strings, High: strings, Medium: strings, Low: strings }),
  error: { type: 'string' },
  plan: { type: 'string' },
  results: { type: 'string' },
  changed_waivers: strings,
  resolved: strings,
  reviewer: { type: 'string' },
})
const HISTORY = object({
  reviews: { type: 'integer' },
  has_report: { type: 'boolean' },
  report: { type: 'string' },
  error: { type: 'string' },
})
const TRIAGE = object({
  decisions: {
    type: 'array',
    items: object({
      finding: { type: 'string' },
      summary: { type: 'string' },
      action: { type: 'string', enum: ['fix', 'ask_user'] },
      why: { type: 'string' },
    }),
  },
})
const FIX = object({
  commit: { type: 'string' },
  files: strings,
  changes: {
    type: 'array',
    items: object({
      finding: { type: 'string' },
      change: { type: 'string' },
      rerun: { type: 'string' },
      fixed: { type: 'boolean' },
    }),
  },
  blocker: { type: 'string' },
  results: { type: 'string' },
})

let resume = false // An earlier review exists, so the next one is a recheck.

/** Quote for a POSIX shell so that no character is expanded. */
function quote(text) {
  return `'${String(text).replace(/'/g, `'\\''`)}'`
}

function buildCommand(round) {
  const waivers = waived.map((id) => `--accept-high ${quote(id)}`).join(' ')
  // A waiver only exists on a recheck, so it forces recheck even in round 1.
  const mode =
    round === 1 && !resume && !waived.length
      ? `${stage} ${quote(name)}`
      : `recheck ${quote(name)} --stage ${stage}`
  const reason = waived.length ? ` ${waivers} --reason ${quote(waiverReason)}` : ''
  const selected = results ? ` --results ${quote(results)}` : ''
  return `python ${launcher} ${mode}${selected}${reason}`
}

function readHistory() {
  // The launcher records the reset, so it still holds after another stop.
  const reset = input.resetCount ? ' --reset' : ''
  return agent(
    `Run this command with the Bash tool in ${worktree} and copy the JSON values it prints, setting error to "". Do nothing else.
If it exits nonzero or prints no JSON, set error to the printed message, reviews to 0, has_report to false and report to "". Never guess values.
Command: python ${launcher} history ${quote(name)} --stage ${stage}${reset}`,
    { schema: HISTORY, phase: 'History', label: 'review history' },
  )
}

function runReview(round) {
  return agent(
    `Run one independent experiment review and report its result. Do not edit, fix or judge anything.
Working directory: ${worktree}
Command: ${buildCommand(round)}
Run it with the Bash tool (POSIX quoting), not PowerShell.
It can take 30 minutes: run it in the background with output and exit code saved to files in a new "mktemp -d" directory, never inside the worktree, then wait with foreground loops under 10 minutes each until the exit code exists. Run it once only.
Exit 0 or 2 means a report was written: read receipt.json beside the printed review.md and copy its verdict, findings ID lists, plan, results ("" if null) reviewer and changed_waivers exactly. Set error to "" then.
Set resolved to the previous finding IDs that section 5 of review.md marks fully resolved. Leave out any that remain, were renumbered or changed tier. Use [] on a first review.
Any other exit means no review: set error to the printed message, with empty lists and strings.`,
    { schema: REVIEW, phase: 'Review', label: `review round ${round}` },
  )
}

function triage(round, review, open, optional) {
  return agent(
    `Decide, without editing anything, whether each finding may be fixed without asking the user.
Working directory: ${worktree}. Report: ${review.report_path}. Approved plan: ${plan}.
Return one decision for each of: ${[...open, ...optional].join(', ')}.
For a Medium, also choose ask_user unless the fix is cheap and clear-cut, such as wording, a label or reporting a result already computed, with nothing to recompute beyond re-rendering.
Choose ask_user if the fix would change the approved plan, research question, metrics, thresholds, data or test split; needs a GPU job, W&B, new paid API spend or a change to existing files under data/; needs a waiver or a scientific judgement call; or if you believe the finding is wrong. Otherwise choose fix. When unsure, choose ask_user.`,
    { schema: TRIAGE, phase: 'Triage', label: `triage round ${round}` },
  )
}

function fix(round, review, ids) {
  return agent(
    `Fix these review findings and nothing else: ${ids.join(', ')}.
Working directory: ${worktree}. Report: ${review.report_path}; follow each finding's Recommendation and acceptance check. Approved plan: ${plan} (never edit it).
Do not change the question, metrics, thresholds, data or test split. Never modify existing files under data/. No GPU jobs, W&B, new paid API spend (including model inference in a rerun), waivers, push or PR.
${stage === 'pre-run' ? 'Rerun the dev validation your fix affects. Do not launch a full run.' : `Rerun what your fix affects into a new run directory, keeping earlier results. The next review checks only one directory${results ? ` (now "${results}")` : ''}, so make the new one a complete run by copying unaffected outputs into it.`}
Run the relevant tests, then make one local commit of only your own changes. Return its hash, the files from "git show --name-only" (or, with no commit, an empty hash and every file you edited), and one plain sentence per finding on what changed and what was rerun ("none" if nothing).
Set results to that new directory, relative to experiments/${name}/results/, or to "" if this is pre-run or you wrote no new one.
Medium findings are optional: if one cannot be done within these limits or breaks a check, revert its edits, report it with fixed false and do not set blocker for it.
If a High fix cannot be done within these limits or a check fails, set blocker to the reason; otherwise set it to "".`,
    { schema: FIX, phase: 'Fix', label: `fix round ${round}` },
  )
}

const rounds = []

function formatCell(text) {
  return String(text).replace(/\|/g, '/').replace(/\s+/g, ' ')
}

let history = null

function buildTable() {
  const rows = []
  rounds.forEach((entry, index) => {
    const next = rounds[index + 1]
    for (const id of [...entry.open, ...entry.extra]) {
      const done = entry.fix && entry.fix.changes.find((c) => c.finding === id)
      // A missing ID is not proof: a finding can move to another tier.
      const after = !next
        ? 'Not re-reviewed'
        : next.open.includes(id) || next.medium.includes(id)
          ? 'Still open'
          : next.resolved.includes(id)
            ? 'Cleared'
            : 'Not confirmed; check report'
      const unnoted = !entry.fixStarted
        ? 'Nothing changed'
        : entry.fix
          ? 'No note from the fixer'
          : 'Unknown: the fix agent failed; check the worktree'
      const edited = entry.fix && entry.fix.files.length
      const decision = entry.decisions.find((d) => d.finding === id)
      rows.push([
        entry.round,
        decision ? `${id}: ${decision.summary}` : id,
        done ? done.change : unnoted,
        edited ? `${entry.fix.files.join(', ')} (${entry.fix.commit || 'not committed'})` : '-',
        done ? done.rerun : '-',
        done ? after : 'Open',
      ])
    }
  })
  if (!rounds.length) return 'No review completed.'
  if (!rows.length) {
    const last = rounds[rounds.length - 1]
    const critical = last.critical.length
      ? `Critical: ${last.critical.join(', ')}; see the report. `
      : ''
    return last.waived.length
      ? `${critical}No unwaived High findings. Waived: ${last.waived.join(', ')}.`
      : `${critical}No High findings.`
  }
  const header = ['Round', 'Finding', 'What changed', 'Files (commit)', 'Rerun', 'Next review']
  return [header, header.map(() => '---'), ...rows]
    .map((row) => `| ${row.map(formatCell).join(' | ')} |`)
    .join('\n')
}

async function finish(status, reason) {
  const last = rounds[rounds.length - 1]
  const result = {
    status,
    reason,
    verdict: last ? last.verdict : '',
    report: last ? last.report : history ? history.report : '',
    medium: last ? last.medium : [],
    rounds,
    table: buildTable(),
  }
  const record = [
    `# ${stage} review loop: ${name}`,
    `Result: ${status}. ${reason}`,
    `Latest report: ${result.report}`,
    `Reviewers: ${rounds.map((r) => `round ${r.round} ${r.reviewer}`).join(', ') || 'none'}`,
    `Medium findings left for you: ${result.medium.join(', ') || 'none'}`,
    result.table,
  ].join('\n\n')
  const saved = await agent(
    `In ${worktree}, write the text below, unchanged, to a new file "loop-${stage}-<UTC timestamp>.md" inside the directory printed by "python ${launcher} path ${quote(name)}". Create nothing else. Return the absolute path.\n\n${record}`,
    { schema: object({ path: { type: 'string' } }), phase: 'Log', label: 'save round log' },
  )
  return { ...result, logPath: saved ? saved.path : '' }
}

history = await readHistory()
if (!history || history.error) {
  const why = history ? history.error : 'agent failed'
  return finish('stopped', `Could not read the review history: ${why}`)
}
resume = history.has_report
const used = history.reviews
// Recording a waiver needs one more review even when the limit is used up.
const limit = waived.length ? Math.max(MAX_REVIEWS, used + 1) : MAX_REVIEWS
if (used >= limit) {
  return finish(
    'stopped',
    `${used} reviews already ran without a clean result. Ask the user; pass resetCount only if they allow more.`,
  )
}

for (let round = used + 1; round <= limit; round++) {
  const review = await runReview(round)
  if (!review || review.error || ![0, 2].includes(review.exit_code)) {
    return finish('stopped', `Review ${round} gave no result: ${review ? review.error : 'agent failed'}`)
  }
  const { findings, verdict } = review
  plan = review.plan
  if (stage === 'post-run') results = review.results
  // A changed finding is no longer covered by the user's waiver.
  const accepted = waived.filter((id) => !review.changed_waivers.includes(id))
  const open = findings.High.filter((id) => !accepted.includes(id))
  const entry = {
    round,
    verdict,
    report: review.report_path,
    critical: findings.Critical,
    medium: findings.Medium,
    reviewer: review.reviewer || '',
    open,
    extra: [], // Mediums fixed along with the Highs.
    waived: accepted,
    resolved: review.resolved,
    decisions: [],
    fixStarted: false,
    fix: null,
  }
  rounds.push(entry)
  log(`Review ${round} by ${entry.reviewer}: ${verdict}, ${open.length} High open`)
  if (!plan) return finish('stopped', `Review ${round} returned no registered plan.`)
  if (review.changed_waivers.length) {
    return finish(
      'stopped',
      `Waived finding changed, so the waiver no longer applies: ${review.changed_waivers.join(', ')}`,
    )
  }
  if (findings.Critical.length) {
    return finish('stopped', `Critical finding: ${findings.Critical.join(', ')}`)
  }
  const scope = waived.length ? 'unwaived High' : 'High'
  const article = waived.length ? 'an' : 'a'
  if (!open.length) {
    return verdict === 'BLOCKED'
      ? finish('stopped', `Blocked without ${article} ${scope} finding; read the report.`)
      : finish('passed', `No ${scope} findings after ${round} review(s).`)
  }
  if (round >= limit) {
    return finish('stopped', `Still open after ${round} reviews: ${open.join(', ')}`)
  }

  const triaged = await triage(round, review, open, findings.Medium)
  if (!triaged) return finish('stopped', 'Triage agent failed.')
  entry.decisions = triaged.decisions
  const held = open.filter(
    (id) => !triaged.decisions.some((d) => d.finding === id && d.action === 'fix'),
  )
  if (held.length) {
    const why = held.map((id) => {
      const decision = triaged.decisions.find((d) => d.finding === id)
      return `${id} (${decision ? decision.why : 'no decision returned'})`
    })
    return finish('stopped', `Needs your decision: ${why.join('; ')}`)
  }

  entry.extra = findings.Medium.filter((id) =>
    triaged.decisions.some((d) => d.finding === id && d.action === 'fix'),
  )
  entry.fixStarted = true
  const fixed = await fix(round, review, [...open, ...entry.extra])
  if (!fixed) return finish('stopped', 'Fix agent failed; check the worktree for partial edits.')
  entry.fix = fixed
  const forbidden = fixed.files.filter((file) => file === plan || file.startsWith('data/'))
  if (forbidden.length) {
    return finish('stopped', `Fix touched protected files: ${forbidden.join(', ')} (${fixed.commit || 'not committed'})`)
  }
  const missed = open.filter((id) => !fixed.changes.some((c) => c.finding === id && c.fixed))
  if (fixed.blocker || !fixed.commit || missed.length) {
    const where = fixed.commit ? `commit ${fixed.commit}` : `uncommitted edits in ${worktree}`
    const left = fixed.files.length ? ` (${where}: ${fixed.files.join(', ')})` : ''
    return finish('stopped', `Fix incomplete: ${fixed.blocker || missed.join(', ') || 'no commit'}${left}`)
  }
  if (stage === 'post-run' && fixed.results) results = fixed.results
}
