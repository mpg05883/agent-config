import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { QueueItem } from '../types'

const PANE = 'message-queue'
const TITLE = 'Queue'

// Change the tag when QueueItem's fields change: it declines what an
// earlier version stored, which outlives a reload.
const items = atom({ plugin: 'message-queue', key: 'items' } as const, [], {
  shape: 'items-1',
})
const isPaused = atom(
  { plugin: 'message-queue', key: 'isPaused' } as const,
  false,
)
const isBusy = atom({ plugin: 'message-queue', key: 'isBusy' } as const, false)
// Next id suffix. Session state, so a reload doesn't reset it and ids made in
// one millisecond stay distinct.
const seq = atom({ plugin: 'message-queue', key: 'seq' } as const, 0)
// Set once the pane has been opened at session start, so a reload doesn't
// reopen it.
const isPaneOpened = atom(
  { plugin: 'message-queue', key: 'isPaneOpened' } as const,
  false,
)

/** Move the item with `id` by `delta` places, clamped to the list. */
function moveBy(list: QueueItem[], id: string, delta: number): QueueItem[] {
  const from = list.findIndex(item => item.id === id)
  if (from < 0) {
    return list
  }
  const to = Math.min(list.length - 1, Math.max(0, from + delta))
  const next = [...list]
  const [item] = next.splice(from, 1)
  if (item !== undefined) {
    next.splice(to, 0, item)
  }
  return next
}

/**
 * Take the top item off the queue in one versioned write; undefined when it
 * is empty. `update` re-runs the function on a version miss, so `taken` is
 * the head of the list that was actually written: two overlapping calls
 * never take the same item.
 */
async function takeTop(
  $: EngineInterface,
): Promise<QueueItem | undefined> {
  let taken: QueueItem | undefined
  await update($, items, list => {
    taken = list[0]
    return list.slice(1)
  })
  return taken
}

/**
 * Submit `item` as the person's words. If the submit is dropped or throws,
 * put the item back on top and pause the queue, so nothing is lost.
 */
async function sendItem(
  $: EngineInterface,
  item: QueueItem,
  consent?: string,
): Promise<void> {
  let failure: string | undefined
  try {
    const sent = await $.prompt.submit(
      consent === undefined
        ? { text: item.text, asUser: true }
        : { text: item.text, asUser: true, consent },
    )
    failure = sent.drop
  } catch (err) {
    failure = err instanceof Error ? err.message : String(err)
  }
  if (failure !== undefined) {
    await update($, items, list => [item, ...list])
    await update($, isPaused, () => true)
    $.ui.toast(`Queue paused: could not send #1 (${failure}). It's back on top.`)
  }
}

/** Take the top item and send it; does nothing when the queue is empty. */
async function sendTop($: EngineInterface, consent: string): Promise<void> {
  const top = await takeTop($)
  if (top !== undefined) {
    await sendItem($, top, consent)
  }
}

/**
 * The `/queue` reply for a message now at `position`: when it will go out,
 * given whether the queue is paused and whether the agent is mid-turn.
 * Each turn end sends one message, so #N goes after N turn ends.
 */
function queuedLine(
  position: number,
  paused: boolean,
  busy: boolean,
): string {
  const head = `Queued as #${position}.`
  const turns =
    position === 1 ? '1 agent turn ends' : `${position} agent turns end`
  if (paused) {
    return (
      `${head} The queue is paused: press Resume, then it goes out ` +
      `after ${turns}` +
      (position === 1 ? ' (at once if the agent is idle).' : '.')
    )
  }
  if (position > 1) {
    return `${head} It goes out after ${turns}.`
  }
  return busy
    ? `${head} It goes out when the current turn ends.`
    : `${head} It goes out after the agent's next turn ends, ` +
        'or press Send next now.'
}

/** Append a message; resolves the queue length, or 0 for blank text. */
async function add($: EngineInterface, value: string): Promise<number> {
  const text = value.trim()
  if (text.length === 0) {
    return 0
  }
  let n = 0
  await update($, seq, v => {
    n = v
    return v + 1
  })
  const id = `${await $.clock.now()}-${n}`
  await update($, items, all => [...all, { id, text }])
  return (await read($, items)).length
}

/** Open the pane; resolves a line saying whether it could be shown. */
async function openPane($: EngineInterface): Promise<string> {
  const opened = await $.ui.open({ id: PANE, title: TITLE })
  return opened.isPlaced
    ? 'Message queue pane opened.'
    : `The queue pane can't be shown here (${opened.reason}). ` +
        'Use /queue <message> to add, and the band above the prompt.'
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'queue',
      description:
        'Queue a message: /queue <message>. Bare /queue opens the pane.',
    })
    // A reload mid-turn can miss the turn end; start from idle. The next
    // turn.start sets it again if a turn really is running.
    await update($, isBusy, () => false)
    let isFirst = false
    await update($, isPaneOpened, opened => {
      isFirst = !opened
      return true
    })
    if (isFirst) {
      void openPane($)
    }

    return next(e)
  })

  on('command.run', { command: 'queue' }, async ($, e) => {
    const count = await add($, e.args)
    const text =
      count > 0
        ? queuedLine(
            count,
            await read($, isPaused),
            await read($, isBusy),
          )
        : await openPane($)

    return { text }
  })

  // A row above the prompt, so the queue is reachable without the pane.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const list = await read($, items)
    const paused = await read($, isPaused)

    if (e.props.hasSurvey) {
      return next(e)
    }

    const { Box, Button, Text } = $.ui.resolve(e)

    return (
      <Box flexDirection="row" gap={1}>
        <Text dimColor>
          Queue: {list.length} waiting{paused ? ' (paused)' : ''}
        </Text>
        <Button
          key="open-queue"
          dimColor
          label="Open queue"
          onPress={() => openPane($).then(line => $.ui.toast(line))}
        />
      </Box>
    )
  })

  // Track whether the main agent is mid-turn (subagent turns don't count).
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) {
      await update($, isBusy, () => true)
    }

    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const done = await next(e)

    if (e.agentId === undefined) {
      await update($, isBusy, () => false)
      const isHeld = await read($, isPaused)

      if (e.reason !== 'answer') {
        // Interrupted or failed: hold the queue instead of firing into it.
        const queued = (await read($, items)).length
        if (queued > 0 && !isHeld) {
          await update($, isPaused, () => true)
          $.ui.toast(`Queue paused (turn ${e.reason}). ${queued} waiting.`)
        }
      } else if (!isHeld) {
        const top = await takeTop($)
        if (top !== undefined) {
          // Not awaited: the submit waits for idle, which this hook precedes.
          void sendItem($, top)
        }
      }
    }

    return done
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Button, Input, Text } = $.ui.resolve(e)
    const list = await read($, items)
    const paused = await read($, isPaused)
    const busy = await read($, isBusy)

    const status = paused
      ? 'Paused: nothing is sent until you resume. Resume while idle sends the top message.'
      : busy
        ? 'Agent is working: the top message goes when it finishes.'
        : 'Agent is idle: the top message goes after its next turn.'

    return (
      <Box flexDirection="column" gap={1}>
        <Input
          key="new"
          value=""
          placeholder="Type a message, Enter to queue it"
          submitLabel="queue"
          rows={2}
          onSubmit={value => add($, value)}
        />
        <Text dimColor>{status}</Text>
        <Box flexDirection="row" gap={1}>
          <Button
            key="pause"
            label={paused ? 'Resume' : 'Pause'}
            onPress={async () => {
              let wasPaused = false
              await update($, isPaused, p => {
                wasPaused = p
                return !p
              })
              // Resume while idle starts the chain. While busy, the turn end
              // sends the top item. Pause never sends.
              if (wasPaused && !(await read($, isBusy))) {
                await sendTop($, 'Pressed Resume in the queue pane')
              }
            }}
          />
          {!busy && list.length > 0 && (
            <Button
              key="send-now"
              variant="primary"
              label="Send next now"
              onPress={() =>
                sendTop($, 'Pressed Send next now in the queue pane')
              }
            />
          )}
          {list.length > 0 && (
            <Button
              key="clear"
              dimColor
              label="Clear all"
              onPress={() => update($, items, () => [])}
            />
          )}
        </Box>
        {list.length === 0 && <Text dimColor>The queue is empty.</Text>}
        {list.map((item, i) => (
          <Box key={item.id} flexDirection="column">
            <Text>
              <Text bold>{i + 1}.</Text> {item.text}
            </Text>
            <Box flexDirection="row" gap={1}>
              <Button
                key={`${item.id}:top`}
                plain
                dimColor
                label="Top"
                onPress={() => update($, items, l => moveBy(l, item.id, -l.length))}
              />
              <Button
                key={`${item.id}:up`}
                plain
                dimColor
                label="Up"
                onPress={() => update($, items, l => moveBy(l, item.id, -1))}
              />
              <Button
                key={`${item.id}:down`}
                plain
                dimColor
                label="Down"
                onPress={() => update($, items, l => moveBy(l, item.id, 1))}
              />
              <Button
                key={`${item.id}:remove`}
                plain
                dimColor
                label="Remove"
                onPress={() =>
                  update($, items, l => l.filter(x => x.id !== item.id))
                }
              />
            </Box>
          </Box>
        ))}
      </Box>
    )
  })
}
