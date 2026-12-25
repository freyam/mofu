// The small one beside the working word. The large picture tells the story of a turn; this one says what Claude does in
// this very second. It is the helper: the kitten of Miso, the puppy of Biscuit. Pure functions; register.tsx owns the clock.
import type { SmallAct } from '../types'
import type { Actor } from './pack'
import type { Part, Sign } from './stage'

type Look = { clip: string; rate?: number; sign?: Sign }
const LOOKS: Record<SmallAct, Look> = {
  think: { clip: 'stay', sign: 'dots' },
  tell: { clip: 'stay', sign: 'lines' },
  write: { clip: 'work' },
  run: { clip: 'go' },
  hurry: { clip: 'go', rate: 1.5 },
  wait: { clip: 'stay' },
}

// What the working line calls it, and what tool runs since when. A tool that takes long is waited for, with a run in between.
export const SOON_MS = 12_000
export function smallAct(mode: string, isTool: boolean, toolMs: number): SmallAct {
  if (isTool) return toolMs < SOON_MS ? 'hurry' : Math.floor((toolMs - SOON_MS) / 9000) % 2 ? 'run' : 'wait'
  if (mode === 'responding') return 'tell'
  if (mode === 'tool-input') return 'write'
  return mode === 'tool-use' ? 'run' : 'think'
}
// When a tool that runs on gets another look, or null.
export const nextLook = (toolMs: number): number => (toolMs < SOON_MS ? SOON_MS - toolMs : 9000 - ((toolMs - SOON_MS) % 9000))

const lengthOf = (body: Actor, clip: string) => {
  const c = body.clips[clip]
  return c ? Math.round((c.frames / c.fps) * 1000) : 0
}

// From what it did to what it does now: out of the old move, into the new one.
export function smallParts(body: Actor, act: SmallAct, before: SmallAct | null): { parts: Part[]; sign?: Sign } {
  const { clip, rate, sign } = LOOKS[act]
  // Somebody drawn in a hurry may only walk and work.
  const own = body.clips[clip] ? clip : 'work'
  const was = before && body.clips[LOOKS[before].clip] ? LOOKS[before].clip : null
  const parts: Part[] = []
  if (was && was !== own && body.clips[`into_${was}`]) parts.push({ clip: `into_${was}`, back: true, ms: lengthOf(body, `into_${was}`) })
  if (was !== own && body.clips[`into_${own}`]) parts.push({ clip: `into_${own}`, ms: lengthOf(body, `into_${own}`) })
  parts.push({ clip: own, ...(rate ? { rate } : {}) })
  return { parts, ...(sign ? { sign } : {}) }
}
