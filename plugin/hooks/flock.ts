// The flock: one item for each file Claude changes, and one helper for each subagent.
import type { Actor } from './pack'
import { placeAt, wayMs, wayOut } from './director'
import { DOOR } from './stage'
import type { Leg, Pup, Sheep, World } from '../types'

export const EMPTY: World = { files: [], isFilesDone: false, sheep: [], pups: [], changedAt: 0 }

const SEEN = 3 // more helpers than these run through the picture to the others, and come back through it
const RUNNERS = 6 // and of those, no more than this at a time
const FAR = -190
const GONE_MS = 12_000 // after this, whoever left is out of sight
const ROW = 5
const HOME = 4

const freeSlot = (taken: readonly number[], most: number) => {
  for (let i = 0; i < most; i++) if (!taken.includes(i)) return i
  return taken.length % most
}

// Brings the items in line with the files. An item keeps its place and its `since` while it stays put. Nothing just
// disappears: what is finished goes home and stays there, and what nobody works on any more leaves the stage.
export function settle(world: World, now: number): World {
  const wanted: { id: string; isIn: boolean }[] = world.files.map(f => ({ id: `file:${f}`, isIn: world.isFilesDone }))

  let sheep = world.sheep.filter(s => s.place !== 'out' || now - s.since < GONE_MS)
  let hasChanged = sheep.length !== world.sheep.length
  sheep = sheep.map((s): Sheep => {
    const w = wanted.find(x => x.id === s.id)
    if (s.place !== 'field' || (w && !w.isIn)) return s
    hasChanged = true
    if (!w) return { ...s, place: 'out', since: now }
    return { ...s, place: 'pen', since: now, from: s.slot, slot: -1 }
  })
  // The home row fills from the left; the oldest ones are covered by the new.
  for (const [i, s] of sheep.entries()) {
    if (s.place === 'pen' && s.slot < 0) sheep[i] = { ...s, slot: freeSlot(sheep.filter(x => x.place === 'pen' && x.slot >= 0).map(x => x.slot), HOME) }
  }
  for (const w of wanted) {
    if (sheep.some(s => s.id === w.id && s.place !== 'out')) continue
    hasChanged = true
    const slot = freeSlot(sheep.filter(s => s.place === 'field').map(s => s.slot), ROW)
    sheep = [...sheep.filter(s => s.id !== w.id), { id: w.id, place: w.isIn ? 'pen' : 'field', since: now, slot: w.isIn ? freeSlot(sheep.filter(s => s.place === 'pen').map(s => s.slot), HOME) : slot }]
  }
  const pen = sheep.filter(s => s.place === 'pen')
  if (pen.length > 2 * HOME) sheep = sheep.filter(s => s.place !== 'pen' || pen.indexOf(s) >= pen.length - 2 * HOME)
  return hasChanged ? { ...world, sheep, changedAt: now } : world
}

// Tests fail: one gets away, out of the door and past all of them.
export const runaway = (world: World, now: number): World => ({ ...world, sheep: [...world.sheep, { id: `away:${now}`, place: 'out', since: now, slot: -1 }], changedAt: now })

// A new turn: what is home stays home, under a name of its own, so that the same file can come again.
export const newTurn = (world: World, now: number): World =>
  settle({ ...world, files: [], isFilesDone: false, sheep: world.sheep.map(s => (s.place === 'pen' && s.id.startsWith('file:') ? { ...s, id: `was:${now}:${s.id}` } : s)) }, now)

// ---- the helpers

export const HELPER_X = 142
const STEP = 24
const RATE = 36 // px per second: they hurry
const rateOf = (body: Actor) => RATE / ((body.clips.go?.speed ?? 2.25) * (body.clips.go?.fps ?? 12))
const once = (body: Actor, clip: string, flip: boolean): Leg[] => {
  const c = body.clips[clip]
  return c ? [{ clip, flip, ms: Math.round((c.frames / c.fps) * 1000) }] : []
}
const walk = (body: Actor, from: number, to: number): Leg => ({ clip: 'go', flip: to < from, toX: to, ms: wayMs(body, 'go', to - from, rateOf(body)), rate: rateOf(body) })

// It may take something along that it got.
const leave = (body: Actor, from: number): Leg => ({ ...walk(body, from, DOOR), clip: body.clips.depart ? 'depart' : 'go' })

export const arrival = (body: Actor, x: number): Leg[] => [walk(body, DOOR, x), ...once(body, 'turn', true), ...once(body, 'into_work', false), { clip: 'work' }]

export function addPup(world: World, body: Actor, id: string, now: number): World {
  if (world.pups.some(p => p.id === id)) return world
  const here = world.pups.filter(p => !p.isLeaving && p.slot >= 0)
  if (here.length >= SEEN) {
    const runs = world.pups.filter(p => p.slot < 0 && now - p.since < 9000).length < RUNNERS
    return { ...world, pups: [...world.pups, { id, slot: -1, x: DOOR, legs: runs ? [{ ...walk(body, DOOR, FAR) }, { clip: '' }] : [{ clip: '' }], since: now }], changedAt: now }
  }
  const slot = freeSlot(here.map(p => p.slot), SEEN)
  return { ...world, pups: [...world.pups, { id, slot, x: DOOR, legs: arrival(body, (body.at ?? HELPER_X) + slot * STEP), since: now }], changedAt: now }
}
// Its work is done. It waits for `sendOff` to say how it leaves.
export const pupDone = (world: World, id: string): World => ({ ...world, pups: world.pups.map(p => (p.id === id ? { ...p, isDone: true } : p)) })

// The helpers who are done go. `meet`: the hero wants to see the last one first, from and to when, and where.
export function sendOff(world: World, body: Actor, now: number, meet: { from: number; to: number; x: number; endX: number } | null): World {
  const left = world.pups.filter(p => !p.isLeaving || now - p.since < GONE_MS + 10_000)
  const last = meet ? left.filter(p => p.isDone && !p.isLeaving && p.slot >= 0).at(-1) : undefined
  let runs = 0
  let hasChanged = left.length !== world.pups.length
  const pups = left.map((p): Pup => {
    if (!p.isDone || p.isLeaving) return p
    hasChanged = true
    // One of the many: back through the picture, and out of the door.
    if (p.slot < 0) return { ...p, isLeaving: true, since: now, x: FAR, legs: runs++ < RUNNERS ? [...(runs > 1 ? [{ clip: '', ms: (runs - 1) * 700 }] : []), leave(body, FAR)] : [{ clip: '' }] }
    const { leg, from } = wayOut(body, p.x, p.legs, now - p.since)
    // What it was doing comes to an end first.
    const start: Leg[] = [...(leg ? [leg] : []), ...(from.act && body.clips[`into_${from.act}`] ? once(body, `into_${from.act}`, from.flip).map(l => ({ ...l, back: true })) : [])]
    const x0 = placeAt(p.x, p.legs, now - p.since)
    const faces = (now_: boolean, want: boolean) => (now_ === want ? [] : once(body, 'turn', now_))
    if (!meet || p !== last) return { ...p, isLeaving: true, since: now, x: x0, legs: [...start, ...faces(from.flip, false), leave(body, from.x)] }
    // To the hero, face to face; then the two are one picture; then off through the door.
    const isLeft = meet.x < from.x
    const way = [...start, ...faces(from.flip, isLeft), ...(Math.abs(meet.x - from.x) > 3 ? [walk(body, from.x, meet.x)] : []), ...faces(isLeft, true)]
    const took = way.reduce((sum, l) => sum + (l.ms ?? 0), 0)
    const rest = body.clips.stay ? 'stay' : 'work'
    const wait: Leg[] = meet.from - now > took ? [{ clip: rest, flip: true, ms: meet.from - now - took }] : []
    return { ...p, isLeaving: true, since: now, x: x0, legs: [...way, ...wait, { clip: '', toX: meet.endX, ms: meet.to - meet.from }, leave(body, meet.endX)] }
  })
  return hasChanged ? { ...world, pups, changedAt: now } : world
}

export const running = (world: World): number => world.pups.filter(p => !p.isDone).length
export const helperLine = (world: World, [one, many]: readonly [string, string]): string => {
  const n = running(world)
  return n ? `${n} ${n === 1 ? one : many} out` : ''
}
