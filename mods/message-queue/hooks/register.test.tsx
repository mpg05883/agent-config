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
