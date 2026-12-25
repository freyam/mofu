// What the stage shows: the live turn, and the demo, which is a turn that nobody typed. Roles and marks only; the two
// files say what they look like.
import type { Live, Request, Sheep, World } from '../types'
import { paceOf, play, START, wayMs } from './director'
import { addPup, EMPTY, pupDone, runaway, sendOff, settle } from './flock'
import type { Actor, Cast } from './pack'
import { DOOR } from './stage'
import type { Part, Player, Scene, Time } from './stage'

const ITEMS = { right: 252, step: 19, most: 5 }
const HOME = { left: 30, step: 11, edge: 92 }
const AWAY = -280 // left of the widest panel's middle

// An item goes at its own pace, or faster when there is a long way ahead.
function trip(body: Actor, from: number, to: number, least = 0): Part {
  const own = paceOf(body, 'go')
  const rate = Math.min(3, Math.max(1, least / own))
  return { clip: 'go', toX: to, rate, ms: wayMs(body, 'go', to - from, rate) }
}
const things = (cast: Cast, clip: string | undefined, x: number) => (cast.char.info.hero.clips[clip ?? '']?.with ?? []).map(({ pic, dx }) => ({ pic, x: x + dx }))
const fieldX = (slot: number) => ITEMS.right - (slot % ITEMS.most) * ITEMS.step

// The demo: what happens, one thing after another, in a world of its own.
export type DemoState = { i: number; live: Live; world: World }
export const DEMO_LENGTH = 6
type DemoStep = { caption: string; ms: number; shot: Request['shot']; world?: (w: World, now: number) => World }
export function demoStep(cast: Cast, i: number): DemoStep | undefined {
  const { name, words, helper } = cast.char.info
  const [item] = cast.place.info.words.item
  const files = (w: World, now: number, names: string[], isFilesDone = false) => settle({ ...w, files: names, isFilesDone }, now)
  const steps: DemoStep[] = [
    { caption: `You send a prompt, and ${name} is ready.`, ms: 3600, shot: 'prompt' },
    { caption: `Claude edits files. Each changed file is a ${item}.`, ms: 6500, shot: 'edit', world: (w, now) => files(w, now, ['a', 'b']) },
    { caption: `Claude sends a helper: a ${words.helper[0]}.`, ms: 7500, shot: 'agent', world: (w, now) => addPup(w, helper, 'demo', now) },
    { caption: `The ${words.helper[0]} is back, and ${name} is glad.`, ms: 10_500, shot: 'care', world: w => pupDone(w, 'demo') },
    { caption: `2 tests fail. A ${item} gets away.`, ms: 6500, shot: 'testsFail', world: runaway },
    { caption: `All tests pass, and everyone goes home. ${words.pass}`, ms: 8000, shot: 'testsPass', world: (w, now) => files(w, now, ['a', 'b'], true) },
  ]
  return steps[i]
}
export function demoAt(cast: Cast, before: DemoState | null, i: number, now: number): DemoState | null {
  const step = demoStep(cast, i)
  if (!step) return null
  const { hero, helper } = cast.char.info
  const live = play(hero, before?.live ?? { ...START, startedAt: now }, { shot: step.shot, caption: step.caption }, now)
  const world = step.world?.(before?.world ?? EMPTY, now) ?? before?.world ?? EMPTY
  return { i, live, world: sendOff(world, helper, now, meeting(cast, live)) }
}

// When and where the hero has the helper beside him, if this shot is about the two of them.
export function meeting(cast: Cast, live: Live): { from: number; to: number; x: number; endX: number } | null {
  let x = live.startX
  let t = live.startedAt
  for (const leg of live.legs) {
    x = leg.toX ?? x
    const guest = cast.char.info.hero.clips[leg.clip]?.guest
    if (guest && !leg.skip) return { from: t, to: t + (leg.ms ?? 0), x: x + guest[0], endX: x + guest[1] }
    t += leg.ms ?? 0
  }
  return null
}

// The time of day, from the local hour.
export function timeOfDay(hour: number): Time {
  if (hour >= 5 && hour < 9) return 'morning'
  if (hour >= 9 && hour < 17) return 'day'
  if (hour >= 17 && hour < 20) return 'golden'
  return 'night'
}

// The chat moves the picture for as long as this, and that is longer than anything takes: he is never frozen.
export const PLAY_MS = 30 * 60_000

function itemPlayer(cast: Cast, s: Sheep, at: number): Player {
  const role = 'item'
  const body = cast.place.info[role]
  const elapsed = at - s.since
  const look = Math.abs([...s.id.replace(/^was:\d+:/, '')].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, 7))
  if (s.place === 'out') {
    const x = s.slot < 0 ? DOOR : fieldX(s.slot)
    return { role, x, elapsed, look, parts: [trip(body, x, AWAY, 90)] }
  }
  if (s.place === 'field') return { role, x: DOOR, elapsed, look, parts: [trip(body, DOOR, fieldX(s.slot)), { clip: 'stay' }] }

  // Home: over the ground to the edge, over the edge in an arc, and there it stays.
  const x = HOME.left + (s.slot % 4) * HOME.step
  const start = s.from === undefined ? DOOR : fieldX(s.from)
  const rest = body.clips.home ? 'home' : 'stay'
  const rise = body.clips[rest]?.rise
  if (rise === undefined) return { role, x: start, elapsed, look, parts: [trip(body, start, x, 60), { clip: rest }] }
  return { role, x: start, elapsed, look, parts: [trip(body, start, HOME.edge, 80), { clip: body.clips.leap ? 'leap' : 'go', toX: x, leap: [20, rise], ms: 500 }, { clip: rest }] }
}

// The live stage. It depends only on its arguments, so the same state gives the same drawing.
export function liveScene(cast: Cast, live: Live, world: World, time: Time): Scene {
  const at = Math.max(live.startedAt, world.changedAt)
  // Home behind field, and in the field the left ones behind: they look left, so every face shows.
  const rank = (s: Sheep) => (s.place === 'pen' ? 0 : 100) - s.slot
  const players: Player[] = [...world.sheep].sort((a, b) => (a.place === 'pen' && b.place === 'pen' ? 0 : rank(a) - rank(b))).map(s => itemPlayer(cast, s, at))
  for (const p of world.pups) players.push({ role: 'helper', x: p.x, elapsed: at - p.since, parts: p.legs })
  players.push({ role: 'hero', x: live.startX, elapsed: at - live.startedAt, parts: live.legs })
  const act = live.legs.at(-1)
  const x = live.legs.reduce((now, leg) => leg.toX ?? now, live.startX)
  return { time, shot: live.shot, players, things: things(cast, act?.clip, x), playMs: PLAY_MS }
}

// When everybody in the live picture is where they go, and a clip that plays once is over.
export function settledAt(cast: Cast, live: Live, world: World): number {
  const at = Math.max(live.startedAt, world.changedAt)
  const ends = liveScene(cast, live, world, 'day').players.map(p => {
    const clip = (p.role === 'item' ? cast.place.info.item : cast.char.info[p.role]).clips[p.parts.at(-1)?.clip ?? '']
    const once = clip && !clip.loop ? (clip.frames / clip.fps) * 1000 : 0
    return p.parts.reduce((sum, part) => sum + (part.ms ?? 0), once) - (p.elapsed ?? 0)
  })
  return at + Math.max(0, ...ends)
}
