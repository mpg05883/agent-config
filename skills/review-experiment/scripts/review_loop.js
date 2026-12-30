export const meta = {
  name: 'review-experiment-loop',
  description: 'Review an experiment and fix High/Medium findings, at most 3 reviews',
  phases: [{ title: 'Review' }, { title: 'Triage' }, { title: 'Fix' }, { title: 'Log' }],
}

// args: {name, stage: 'pre-run'|'post-run', worktree, results?, acceptHigh?: ['High 1'], reason?}
// Returns {status: 'passed'|'stopped', reason, verdict, rounds, table, logPath}.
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

function buildCommand(round) {
  const waivers = waived.map((id) => `--accept-high "${id}"`).join(' ')
  // A waiver only exists on a recheck, so it forces recheck even in round 1.
  const mode =
    round === 1 && !waived.length ? `${stage} ${name}` : `recheck ${name} --stage ${stage}`
  const reason = waived.length ? ` ${waivers} --reason ${JSON.stringify(waiverReason)}` : ''
  const selected = results ? ` --results ${JSON.stringify(results)}` : ''
  return `python ${launcher} ${mode}${selected}${reason}`
}

function runReview(round) {
  return agent(
    `Run one independent experiment review and report its result. Do not edit, fix or judge anything.
Working directory: ${worktree}
Command: ${buildCommand(round)}
It can take 30 minutes: run it in the background with output and exit code saved to files, then wait with foreground loops under 10 minutes each until the exit code exists. Run it once only.
Exit 0 or 2 means a report was written: read receipt.json beside the printed review.md and copy its verdict, findings ID lists, plan, results ("" if null) and changed_waivers exactly. Set error to "" then.
Any other exit means no review: set error to the printed message, with empty lists and strings.`,
    { schema: REVIEW, phase: 'Review', label: `review round ${round}` },
  )
}

function triage(round, review, open) {
  return agent(
    `Decide, without editing anything, whether each finding may be fixed without asking the user.
Working directory: ${worktree}. Report: ${review.report_path}. Approved plan: ${plan}.
Return one decision for each of: ${open.join(', ')}.
Choose ask_user if the fix would change the approved plan, research question, metrics, thresholds, data or test split; needs a GPU job, W&B, new paid API spend or a change to existing files under data/; needs a waiver or a scientific judgement call; or if you believe the finding is wrong. Otherwise choose fix. When unsure, choose ask_user.`,
    { schema: TRIAGE, phase: 'Triage', label: `triage round ${round}` },
  )
}

function fix(round, review, open) {
  return agent(
    `Fix these review findings and nothing else: ${open.join(', ')}.
Working directory: ${worktree}. Report: ${review.report_path}; follow each finding's Recommendation and acceptance check. Approved plan: ${plan} (never edit it).
Do not change the question, metrics, thresholds, data or test split. Never modify existing files under data/. No GPU jobs, W&B, new paid API spend (including model inference in a rerun), waivers, push or PR.
${stage === 'pre-run' ? 'Rerun the dev validation your fix affects. Do not launch a full run.' : `Rerun what your fix affects into a new run directory, keeping earlier results. The next review checks only one directory${results ? ` (now "${results}")` : ''}, so make the new one a complete run by copying unaffected outputs into it.`}
Run the relevant tests, then make one local commit of only your own changes. Return its hash, the files from "git show --name-only", and one plain sentence per finding on what changed and what was rerun ("none" if nothing).
Set results to that new directory, relative to experiments/${name}/results/, or to "" if this is pre-run or you wrote no new one.
If a fix cannot be done within these limits or a check fails, set blocker to the reason; otherwise set it to "".`,
    { schema: FIX, phase: 'Fix', label: `fix round ${round}` },
  )
}

const rounds = []

function formatCell(text) {
  return String(text).replace(/\|/g, '/').replace(/\s+/g, ' ')
}

function buildTable() {
  const rows = []
  rounds.forEach((entry, index) => {
    const next = rounds[index + 1]
    for (const id of entry.open) {
      const done = entry.fix && entry.fix.changes.find((c) => c.finding === id)
      const after = !next
        ? 'Not re-reviewed'
        : next.open.includes(id) || next.critical.includes(id)
          ? 'Still open'
          : 'Cleared'
      const decision = entry.decisions.find((d) => d.finding === id)
      rows.push([
        entry.round,
        decision ? `${id}: ${decision.summary}` : id,
        done ? done.change : 'Nothing changed',
        done ? `${entry.fix.files.join(', ')} (${entry.fix.commit})` : '-',
        done ? done.rerun : '-',
        done ? after : 'Open',
      ])
    }
  })
  if (!rows.length) return 'No High or Medium findings.'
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
    report: last ? last.report : '',
    rounds,
    table: buildTable(),
  }
  const record = [
    `# ${stage} review loop: ${name}`,
    `Result: ${status}. ${reason}`,
    `Latest report: ${result.report}`,
    result.table,
  ].join('\n\n')
  const saved = await agent(
    `In ${worktree}, write the text below, unchanged, to a new file "loop-${stage}-<UTC timestamp>.md" inside the directory printed by "git rev-parse --git-path experiment-reviews/${name}". Create nothing else. Return the absolute path.\n\n${record}`,
    { schema: object({ path: { type: 'string' } }), phase: 'Log', label: 'save round log' },
  )
  return { ...result, logPath: saved ? saved.path : '' }
}

for (let round = 1; round <= MAX_REVIEWS; round++) {
  const review = await runReview(round)
  if (!review || review.error || ![0, 2].includes(review.exit_code)) {
    return finish('stopped', `Review ${round} gave no result: ${review ? review.error : 'agent failed'}`)
  }
  const { findings, verdict } = review
  plan = review.plan
  if (stage === 'post-run') results = review.results
  const open = [...findings.High, ...findings.Medium].filter((id) => !waived.includes(id))
  const entry = {
    round,
    verdict,
    report: review.report_path,
    critical: findings.Critical,
    open,
    decisions: [],
    fix: null,
  }
  rounds.push(entry)
  log(`Review ${round}: ${verdict}, ${open.length} High/Medium open`)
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
  if (!open.length) {
    return verdict === 'BLOCKED'
      ? finish('stopped', 'Blocked without a High or Medium finding; read the report.')
      : finish('passed', `No High or Medium findings after ${round} review(s).`)
  }
  if (round === MAX_REVIEWS) {
    return finish('stopped', `Still open after ${MAX_REVIEWS} reviews: ${open.join(', ')}`)
  }

  const triaged = await triage(round, review, open)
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

  const fixed = await fix(round, review, open)
  if (!fixed) return finish('stopped', 'Fix agent failed; check the worktree for partial edits.')
  entry.fix = fixed
  const forbidden = fixed.files.filter((file) => file === plan || file.startsWith('data/'))
  if (forbidden.length) {
    return finish('stopped', `Fix touched protected files: ${forbidden.join(', ')} (${fixed.commit})`)
  }
  const missed = open.filter((id) => !fixed.changes.some((c) => c.finding === id && c.fixed))
  if (fixed.blocker || !fixed.commit || missed.length) {
    return finish('stopped', `Fix incomplete: ${fixed.blocker || missed.join(', ') || 'no commit'}`)
  }
  if (stage === 'post-run' && fixed.results) results = fixed.results
}
