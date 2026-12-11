import { expect, test } from 'claude-code/testing'

const PANE = {
  plugin: 'message-queue',
  component: 'Pane',
  requestId: 'message-queue',
  props: {
    title: 'Queue',
    isFocused: false,
    bodyColumns: 60,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

const END = {
  answer: 'done',
  durationMs: 10,
  turnId: 't1',
} as const

test('reorder, then the top message goes when a turn ends', async ($, on) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  on('turn.start', () => ({ turnId: 't1' }))
  on('turn.complete', () => ({ text: '' }))

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await ui.input({ key: 'new', text: 'first' })
  await ui.input({ key: 'new', text: 'second' })
  await ui.input({ key: 'new', text: 'third' })

  // Move "third" to the top.
  const third = await ui.find({ type: 'Text', text: /3\. third/ })
  expect(third).toBeDefined()
  const tops = await ui.findAll({ type: 'Button', text: /^Top$/ })
  expect(tops).toHaveLength(3)
  await ui.press({ key: tops[2]!.key! })
  expect(await ui.find({ type: 'Text', text: /1\. third/ })).toBeDefined()

  await $.turn.complete({ ...END, reason: 'answer', isAborted: false })
  expect(sent).toEqual(['third'])
  expect(await ui.find({ type: 'Text', text: /1\. first/ })).toBeDefined()
  await ui.unmount()
})

test('an interrupted turn pauses the queue instead of sending', async (
  $,
  on,
) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  on('turn.complete', () => ({ text: '' }))
  on('ui.toast', () => ({ value: undefined }))

  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.input({ key: 'new', text: 'later' })

  await $.turn.complete({ ...END, reason: 'aborted', isAborted: true })
  expect(sent).toEqual([])
  expect(await ui.find({ key: 'pause' })).toBeDefined()
  expect((await ui.find({ key: 'pause' }))?.text).toBe('Resume')

  // Paused: a normal end sends nothing either.
  await $.turn.complete({ ...END, reason: 'answer', isAborted: false })
  expect(sent).toEqual([])
  await ui.unmount()
})

test('/queue <message> adds to the queue and the band counts it', async (
  $,
  on,
) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))

  const ran = await $.command.run({
    command: 'queue',
    args: 'from chat',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: false, columns: 80 },
  })
  expect(ran?.text).toMatch(/Queued as #1/)

  const band = await $.ui.mount({
    plugin: 'message-queue',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: {
      hasSurvey: false,
      isCollapsed: false,
      isWorking: false,
      maxRows: 3,
      bodyColumns: 80,
      scroll: { offset: 0, bodyRows: 3 },
      view: {},
    },
  })
  const count = await band.find({ type: 'Text', text: /Queue: 1 waiting/ })
  expect(count).toBeDefined()
  await band.unmount()

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(await ui.find({ type: 'Text', text: /1\. from chat/ })).toBeDefined()
  await ui.unmount()
})

/** Queue `texts` through the pane's field, in order. */
async function queueAll(
  ui: { input: (t: { key: string; text: string }) => Promise<unknown> },
  texts: string[],
): Promise<void> {
  for (const text of texts) {
    await ui.input({ key: 'new', text })
  }
}

test('subagent turns send nothing', async ($, on) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  on('turn.complete', () => ({ text: '' }))

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await queueAll(ui, ['only'])

  await $.turn.complete({
    ...END,
    reason: 'answer',
    isAborted: false,
    agentId: 'sub-1',
  })
  expect(sent).toEqual([])
  expect(await ui.find({ type: 'Text', text: /1\. only/ })).toBeDefined()
  await ui.unmount()
})

test('the queue drains one message per turn, top first', async ($, on) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  on('turn.complete', () => ({ text: '' }))

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await queueAll(ui, ['a', 'b', 'c'])

  for (const want of [['a'], ['a', 'b'], ['a', 'b', 'c'], ['a', 'b', 'c']]) {
    await $.turn.complete({ ...END, reason: 'answer', isAborted: false })
    expect(sent).toEqual(want)
  }
  expect(await ui.find({ type: 'Text', text: /The queue is empty/ }))
    .toBeDefined()
  await ui.unmount()
})

test('a double press of Send next now never sends one item twice', async (
  $,
  on,
) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await queueAll(ui, ['x', 'y'])

  await Promise.all([
    ui.press({ key: 'send-now' }),
    ui.press({ key: 'send-now' }),
  ])
  expect([...sent].sort()).toEqual(['x', 'y'])
  await ui.unmount()
})

test('a refused send puts the message back on top and pauses', async (
  $,
  on,
) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  on('prompt.submit', () => ({ drop: 'blocked by a hook' }))
  on('turn.complete', () => ({ text: '' }))
  on('ui.toast', () => ({ value: undefined }))

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await queueAll(ui, ['keep me', 'second'])

  await $.turn.complete({ ...END, reason: 'answer', isAborted: false })
  expect(await ui.find({ type: 'Text', text: /1\. keep me/ })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: /2\. second/ })).toBeDefined()
  expect((await ui.find({ key: 'pause' }))?.text).toBe('Resume')
  await ui.unmount()
})

test('the /queue reply says when the message will go out', async (
  $,
  on,
) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  on('turn.start', () => ({ turnId: 't1' }))
  // Resume while idle sends #1, so the submit needs an answer.
  on('prompt.submit', (_, e) => ({ text: e.text }))
  const queue = async (args: string) =>
    (
      await $.command.run({
        command: 'queue',
        args,
        origin: { kind: 'composer' },
        presentation: { isFullscreen: false, columns: 80 },
      })
    )?.text

  // Idle, first in line.
  expect(await queue('one')).toBe(
    "Queued as #1. It goes out after the agent's next turn ends, " +
      'or press Send next now.',
  )
  // Further back in line.
  expect(await queue('two')).toBe(
    'Queued as #2. It goes out after 2 agent turns end.',
  )

  // Paused.
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await ui.press({ key: 'pause' })
  expect(await queue('three')).toBe(
    'Queued as #3. The queue is paused: press Resume, then it goes out ' +
      'after 3 agent turns end.',
  )
  await ui.press({ key: 'pause' })
  await ui.press({ key: 'clear' })
  await ui.unmount()

  // First in line while the agent is mid-turn.
  await $.turn.start({ text: 'work', turnId: 't2' })
  expect(await queue('four')).toBe(
    'Queued as #1. It goes out when the current turn ends.',
  )
})

/** The `$.session.start` input every start test uses. */
const START = { cwd: '/', surface: 'desktop', isInteractive: true } as const

// The mod's tsconfig has no DOM or Node types; the runtime still has timers.
declare function setTimeout(fn: () => void, ms: number): unknown

test('the pane opens once per session, not on every reload', async ($, on) => {
  let opens = 0
  on('command.register', () => ({ value: { command: 'queue' } }))
  on('ui.open', () => {
    opens++
    return { value: { isPlaced: true } }
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))

  // A reload runs `session.start` again; the session state stays.
  await $.session.start(START)
  await $.session.start(START)
  await new Promise(resolve => setTimeout(resolve, 0))
  expect(opens).toBe(1)
})

test('the id counter survives a reload, so same-millisecond ids differ', async (
  $,
  on,
) => {
  on('clock.now', () => ({ value: 7 }))
  // A reload resets the module, not the session state: the counter stands.
  // The counter already stands at 41, as in a session that has run a while.
  // A stand-in holds it; every other key goes to the real session state.
  let seq = { value: 41, version: 1 }
  on('state.get', (_, e, next) =>
    e.key === 'seq' ? { value: seq } : next(e),
  )
  on('state.set', (_, e, next) => {
    if (e.key !== 'seq') {
      return next(e)
    }
    seq = { value: e.value as number, version: seq.version + 1 }
    return { value: { isSet: true, version: seq.version } }
  })

  await $.command.run({
    command: 'queue',
    args: 'after reload',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: false, columns: 80 },
  })

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(await ui.find({ key: '7-41:top' })).toBeDefined()
  await ui.unmount()
})

test('a reload mid-turn does not leave the agent marked busy', async (
  $,
  on,
) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  on('command.register', () => ({ value: { command: 'queue' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('turn.start', () => ({ turnId: 't1' }))

  // A turn is running when the mod reloads, and its end is never heard.
  await $.turn.start({ text: 'work', turnId: 't1' })
  await $.session.start(START)

  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await ui.input({ key: 'new', text: 'next' })
  expect(await ui.find({ type: 'Text', text: /Agent is idle/ })).toBeDefined()
  expect(await ui.find({ key: 'send-now' })).toBeDefined()
  await ui.unmount()
})

type TestArgs = Parameters<
  Extract<Parameters<typeof test>[1], (...args: any) => any>
>

/** Mount the pane with `texts` queued, then Pause; submits are recorded. */
async function pausedQueue(
  $: TestArgs[0],
  on: TestArgs[1],
  texts: string[],
) {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  on('turn.start', () => ({ turnId: 't1' }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await queueAll(ui, texts)
  await ui.press({ key: 'pause' })
  return { ui, sent }
}

test('Resume while idle sends #1', async ($, on) => {
  const { ui, sent } = await pausedQueue($, on, ['a', 'b'])
  expect(sent).toEqual([])
  await ui.press({ key: 'pause' })
  expect(sent).toEqual(['a'])
  expect(await ui.find({ type: 'Text', text: /1\. b/ })).toBeDefined()
  await ui.unmount()
})

test('Resume while busy only clears the pause', async ($, on) => {
  const { ui, sent } = await pausedQueue($, on, ['a'])
  await $.turn.start({ text: 'work', turnId: 't2' })
  await ui.press({ key: 'pause' })
  expect(sent).toEqual([])
  expect((await ui.find({ key: 'pause' }))?.text).toBe('Pause')
  expect(await ui.find({ type: 'Text', text: /1\. a/ })).toBeDefined()
  await ui.unmount()
})

test('Pause never sends', async ($, on) => {
  let now = 0
  on('clock.now', () => ({ value: ++now }))
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await queueAll(ui, ['a'])
  await ui.press({ key: 'pause' })
  expect(sent).toEqual([])
  expect((await ui.find({ key: 'pause' }))?.text).toBe('Resume')
  await ui.unmount()
})

test('Resume with an empty queue sends nothing', async ($, on) => {
  const { ui, sent } = await pausedQueue($, on, [])
  await ui.press({ key: 'pause' })
  expect(sent).toEqual([])
  expect((await ui.find({ key: 'pause' }))?.text).toBe('Pause')
  await ui.unmount()
})
