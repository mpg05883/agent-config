export type QueueItem = { id: string; text: string }

declare module 'claude-code' {
  interface PluginState {
    'Queue': {
      items: Shaped<QueueItem[]>
      isPaused: boolean
      isBusy: boolean
      isPaneOpened: boolean
      seq: number
    }
  }
}
