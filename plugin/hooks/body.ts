// What somebody does when nobody asks for anything: small habits, never the same one soon again. While you read the answer
// they are quiet and stay where they are; then they look around; then they get cosy, and then they sleep.
// Pure functions; register.tsx owns the clock.
import type { ShotName } from '../types'
import type { Actor } from './pack'

export type Habit = Extract<ShotName, 'gaze' | 'sit' | 'content' | 'stretch' | 'stroll' | 'home' | 'sniff' | 'sip'>
export const HABITS: Record<Habit, string> = { gaze: 'look', sit: 'watch', content: 'glad', stretch: 'fidget', stroll: 'go', home: 'look', sniff: 'search', sip: 'drink' }

// Three quarters of all next prompts come within three and a half minutes. After that he may sleep.
export const SLEEP_AT = 4 * 60_000
const MOODS: { until: number; pause: [number, number]; does: Partial<Record<Habit, number>> }[] = [
  { until: 45_000, pause: [7000, 12_000], does: { gaze: 3, sit: 3, content: 3, stretch: 2 } },
  { until: 150_000, pause: [9000, 17_000], does: { gaze: 2, sit: 2, content: 2, stretch: 2, stroll: 3, home: 3, sniff: 3, sip: 2 } },
  { until: SLEEP_AT, pause: [13_000, 22_000], does: { sit: 4, content: 4, stretch: 3, sip: 1 } },
]

// Who likes what more, or less. Somebody new has what the animal brings: a bird or a swimmer moves more than a walker.
const LIKES: Record<string, Partial<Record<Habit, number>>> = {
  collie: { home: 3, sit: 2, content: 0.5 }, // he counts them once more
  golden: { stroll: 2, content: 2, sip: 1.5, gaze: 0.5 },
  cat: { gaze: 2, stretch: 2, stroll: 0.3, sniff: 0.5, sip: 0.7 },
  samoyed: { content: 2, sit: 2, sniff: 1.5, home: 0.7 },
  otter: { content: 2, sip: 2, gaze: 0.7 },
  dolphin: { stroll: 3, stretch: 1.5, sit: 0.4 },
  bird: { gaze: 2, stroll: 2, stretch: 1.5, sit: 0.6 },
}
const BY_KIND: Record<string, Partial<Record<Habit, number>>> = { swims: { stroll: 2 }, flies: { stroll: 2, gaze: 1.5 } }

type Who = { id: string; moves: string; habits?: Partial<Record<string, number>>; hero: Actor }

// The next thing, and in how long. `recent`: what he did last, the newest at the end. `dice` gives numbers from 0 to 1.
export function nextHabit(who: Who, restedMs: number, recent: readonly string[], dice: () => number): { shot: Habit | 'sleep'; inMs: number } {
  const mood = MOODS.find(m => restedMs < m.until)
  if (!mood) return { shot: 'sleep', inMs: 0 }
  const [least, most] = mood.pause
  const inMs = Math.round(least + (most - least) * dice())
  if (restedMs + inMs >= SLEEP_AT) return { shot: 'sleep', inMs: Math.max(0, SLEEP_AT - restedMs) }
  const likes = who.habits ?? LIKES[who.id] ?? BY_KIND[who.moves] ?? {}
  const can = (Object.keys(mood.does) as Habit[]).filter(h => who.hero.clips[HABITS[h]])
  // Not one of the last three; if there is so little to choose from, at least not the last one.
  const fresh = can.filter(h => !recent.slice(-3).includes(h))
  const all = fresh.length ? fresh : can.filter(h => h !== recent.at(-1))
  if (!all.length) return { shot: 'gaze', inMs }
  const weight = (h: Habit) => (mood.does[h] ?? 0) * (likes[h] ?? 1)
  let at = dice() * all.reduce((sum, h) => sum + weight(h), 0)
  for (const h of all) {
    at -= weight(h)
    if (at <= 0) return { shot: h, inMs }
  }
  return { shot: all[0] ?? 'gaze', inMs }
}
