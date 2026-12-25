// A long rest: the chat has nothing to move any more, and gets a new still picture a few times a second. So somebody who
// sleeps goes on breathing for hours, and it costs little. Pure functions; register.tsx owns the clock.
import type { Live, World } from '../types'
import type { Cast } from './pack'
import { liveScene } from './scenes'
import { composeScene } from './stage'
import type { Land, Time } from './stage'

// How long one picture stays, in ms.
export const BEAT_MS = 500

export function pictureAt(cast: Cast, live: Live, world: World, time: Time, scale: number, land: Land, now: number): string {
  const beat = (ms: number) => Math.floor(ms / BEAT_MS + 1e-6) * BEAT_MS
  return composeScene(liveScene(cast, live, world, time), cast, scale, land, { actors: Math.max(0, beat(now - Math.max(live.startedAt, world.changedAt))), land: beat(now % 3_600_000) })
}
