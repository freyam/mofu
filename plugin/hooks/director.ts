// The director: which shot plays, how long it holds, and how the hero gets there.
// Pure functions over plain data. register.tsx owns the clock and the timer.
import type { Leg, Live, Request, ShotName } from '../types'
import { clipName } from './pack'
import type { Actor } from './pack'
import { DOOR } from './stage'

type ShotSpec = {
  clip: string
  // Where the hero is for it. Home is on the left of the stage, the items are on the right.
  x: number
  flip?: boolean
  // A slow walk during the shot itself, in px.
  creep?: number
  // At least this long on screen, not counting the way there.
  minMs: number
  // A higher number may cut a lower one short. Equal numbers wait their turn.
  priority: number
  // Runs through the door and comes back with something before he settles.
  fetches?: boolean
  // Walks the field once, there and back, before he settles.
  patrols?: boolean
  // Runs, not trots, to the place.
  fast?: boolean
  // What follows by itself when the shot has had its time.
  next?: ShotName
}

const WORK = 1
const NEWS = 3
const PERSON = 4

export const SHOTS: Record<ShotName, ShotSpec> = {
  rest: { clip: 'idle', x: 104, minMs: 0, priority: 0 },
  hello: { clip: 'greet', x: 116, minMs: 1750, priority: 0, next: 'rest' },
  prompt: { clip: 'ready', x: 110, minMs: 1300, priority: 2, next: 'think' },
  think: { clip: 'look', x: 100, minMs: 900, priority: 0 },
  search: { clip: 'search', x: 90, minMs: 1500, priority: WORK },
  read: { clip: 'read', x: 92, creep: 24, minMs: 1500, priority: WORK },
  edit: { clip: 'work', x: 116, minMs: 1500, priority: WORK },
  run: { clip: 'watch', x: 92, minMs: 1500, priority: WORK, patrols: true },
  // The files stand on the right: he looks at them, sniffs at them, and waits beside them for what the tests say.
  review: { clip: 'look', x: 140, minMs: 1500, priority: WORK },
  check: { clip: 'search', x: 136, minMs: 1500, priority: WORK },
  test: { clip: 'ready', x: 136, minMs: 1500, priority: WORK },
  // He brings what is needed, and then he works with it.
  build: { clip: 'work', x: 116, minMs: 3000, priority: WORK, fetches: true },
  send: { clip: 'look', x: 146, minMs: 1500, priority: WORK },
  wait: { clip: 'watch', x: 138, minMs: 1500, priority: WORK },
  write: { clip: 'work', x: 116, minMs: 1200, priority: 0 },
  tell: { clip: 'glad', x: 110, minMs: 1200, priority: 0 },
  web: { clip: 'glad', x: 108, minMs: 3000, priority: WORK, fetches: true },
  agent: { clip: 'watch', x: 96, minMs: 1500, priority: WORK },
  ask: { clip: 'wait', x: 124, minMs: 1500, priority: PERSON },
  compact: { clip: 'drink', x: 108, minMs: 2000, priority: 2 },
  error: { clip: 'oops', x: 108, minMs: 1100, priority: 2, next: 'think' },
  testsFail: { clip: 'worry', x: 96, minMs: 3000, priority: NEWS, fast: true, next: 'think' },
  testsPass: { clip: 'cheer', x: 112, flip: true, minMs: 2500, priority: NEWS, fast: true, next: 'think' },
  pushed: { clip: 'proud', x: 108, minMs: 2000, priority: NEWS, next: 'think' },
  merged: { clip: 'celebrate', x: 116, minMs: 2500, priority: NEWS, next: 'think' },
  done: { clip: 'call', x: 108, minMs: 1400, priority: PERSON, next: 'rest' },
  stopped: { clip: 'worry', x: 108, minMs: 1500, priority: PERSON, next: 'rest' },
  // The last helper is back. This is where a character shows what he stands for.
  care: { clip: 'care', x: 96, minMs: 4600, priority: 2, next: 'think' },
  fidget: { clip: 'fidget', x: 104, minMs: 2000, priority: 0, next: 'think' },
  sleep: { clip: 'sleep', x: 108, minMs: 0, priority: 0 },
  // Meanwhile (mind.ts). What comes after is what Claude still does; register.tsx says it.
  ponder: { clip: 'watch', x: 100, minMs: 6000, priority: 0 },
  muse: { clip: 'fidget', x: 100, minMs: 2000, priority: 0 },
  pace: { clip: 'look', x: 92, minMs: 1500, priority: 0, patrols: true },
  peer: { clip: 'look', x: 148, minMs: 4500, priority: 0 },
  antsy: { clip: 'ready', x: 138, minMs: 3500, priority: 0 },
  sitout: { clip: 'watch', x: 138, minMs: 8000, priority: 0 },
  relief: { clip: 'glad', x: 112, minMs: 1800, priority: WORK, next: 'think' },
  nudge: { clip: 'call', x: 124, minMs: 1400, priority: PERSON, next: 'ask' },
  welcome: { clip: 'greet', x: 116, minMs: 1750, priority: NEWS, next: 'think' },
  // The habits (body.ts). Any news cuts them short.
  gaze: { clip: 'look', x: 104, minMs: 4500, priority: 0, next: 'rest' },
  sit: { clip: 'watch', x: 104, minMs: 7000, priority: 0, next: 'rest' },
  content: { clip: 'glad', x: 104, minMs: 4000, priority: 0, next: 'rest' },
  stretch: { clip: 'fidget', x: 104, minMs: 2000, priority: 0, next: 'rest' },
  stroll: { clip: 'idle', x: 134, minMs: 2600, priority: 0, next: 'rest' },
  // To the pen, the basket or the nest, for a look at what is in it.
  home: { clip: 'look', x: 82, flip: true, minMs: 4000, priority: 0, next: 'rest' },
  sniff: { clip: 'search', x: 124, minMs: 4000, priority: 0, next: 'rest' },
  sip: { clip: 'drink', x: 108, minMs: 4000, priority: 0, next: 'rest' },
}

// `act`: the clip he comes out of. `into_dig` leads from standing into the digging, and backwards out of it again.
export type Pose = { x: number; flip: boolean; stance: string; act?: string }

const poseOf = (hero: Actor, clip: string) => hero.clips[clip]?.pose ?? 'stand'
const GUEST_MS = 3000
const STILL_MS = 250 // longer than this, nobody holds a picture
const NEAR = 10 // closer than this, the hero stays where he is

const clipMs = (hero: Actor, clip: string) => {
  const c = hero.clips[clip]
  return c ? Math.round((c.frames / c.fps) * 1000) : 0
}
// Pixels per second: the clip's own, so feet do not slide.
export const paceOf = (body: Actor, clip: string) => {
  const c = body.clips[clip]
  return c?.speed ? Math.abs(c.speed) * c.fps : 27
}

// The frame counts at which a loop can stop, around the one wanted.
function goodStop(c: Actor['clips'][string], frames: number): number {
  const outs = c.outs ?? [0]
  let best = c.frames
  for (let round = Math.max(0, Math.floor(frames / c.frames) - 1); round <= frames / c.frames + 1; round++) {
    for (const o of outs) {
      const f = round * c.frames + o
      if (f > 1 && Math.abs(f - frames) < Math.abs(best - frames)) best = f
    }
  }
  return best
}
// How long a way takes. It ends where the legs are together, so that standing still can follow.
export function wayMs(body: Actor, clip: string, px: number, rate = 1): number {
  const c = body.clips[clip]
  if (!c) return 0
  const fps = c.fps * rate
  return Math.round((goodStop(c, (Math.abs(px) / (paceOf(body, clip) * rate)) * fps) / fps) * 1000)
}

// The way from a pose to a shot: come out of the last act, get up, turn, go there, turn back, settle, act.
export function choreograph(hero: Actor, from: Pose, name: ShotName): { legs: Leg[]; introMs: number; end: Pose } {
  const shot = SHOTS[name]
  const legs: Leg[] = []
  const act = clipName(hero, shot.clip)
  const stance = poseOf(hero, act)
  const go = clipName(hero, 'go')
  const sprint = clipName(hero, 'sprint')
  // A character without the clip simply changes from one hold to the next.
  const once = (clip: string, flipped = false, isBack = false) => {
    if (hero.clips[clip]) legs.push({ clip, flip: flipped, ms: clipMs(hero, clip), ...(isBack ? { back: true } : {}) })
  }
  const wantFlip = shot.flip ?? false
  const far = Math.abs(shot.x - from.x) > NEAR
  const isTrip = Boolean(shot.fetches || shot.patrols)
  // He turns on his feet: from sitting he gets up for it, and sits down again.
  const hasToMove = far || isTrip || wantFlip !== from.flip
  const hasToSettle = stance !== 'stand' && (from.stance !== stance || hasToMove)
  let { x, flip } = from

  // The same again, in the same place: he just goes on.
  if (from.act === act && !far && !isTrip && flip === wantFlip && !shot.creep && hero.clips[act]?.loop) {
    return { legs: [{ clip: act, flip }], introMs: 0, end: from }
  }
  // Still on his way, and the next thing is the same way: he does not stop for that.
  const goesOn = far && !isTrip && from.act === (shot.fast ? sprint : go) && shot.x < from.x === flip
  if (from.act && !goesOn) {
    if (hero.clips[`out_${from.act}`]) once(`out_${from.act}`, flip)
    else if (hero.clips[from.act]?.loop) once(`into_${from.act}`, flip, true)
  }
  if (from.stance !== 'stand' && (from.stance !== stance || hasToMove)) once(`leave_${from.stance}`, flip)

  const turnTo = (to: boolean) => {
    if (to === flip) return
    once('turn', flip) // starts on the old side, ends on the new one
    flip = to
  }
  const travel = (clip: string, to: number) => {
    turnTo(to < x)
    // A bird takes off before she flies, and what somebody brings has to be put somewhere.
    if (!goesOn) once(`into_${clip}`, flip)
    legs.push({ clip, flip, toX: to, ms: wayMs(hero, clip, to - x) })
    once(`out_${clip}`, flip)
    x = to
  }
  const home = shot.x
  if (far) travel(shot.fast ? sprint : go, home)
  if (!isTrip) turnTo(wantFlip)
  if (hasToSettle && !isTrip) once(`enter_${stance}`, flip)

  // The minimum time counts from here, so a quick answer calls him back half way.
  const introMs = legs.reduce((sum, l) => sum + (l.ms ?? 0), 0)
  if (shot.fetches) {
    travel(sprint, DOOR)
    // Behind the door nobody sees him turn.
    flip = true
    travel(clipName(hero, 'fetch'), home)
  }
  if (shot.patrols) {
    travel(go, home + 62)
    travel(go, home)
  }
  if (isTrip) {
    turnTo(wantFlip)
    if (hasToSettle) once(`enter_${stance}`, flip)
  }
  // The small one needs a moment to come close.
  if (hero.clips[act]?.guest) {
    const calm = clipName(hero, 'idle')
    const c = hero.clips[calm]
    const gone = legs.reduce((sum, l) => sum + (l.ms ?? 0), 0)
    if (c && gone < GUEST_MS && poseOf(hero, calm) === stance) legs.push({ clip: calm, flip, ms: Math.round((goodStop(c, ((GUEST_MS - gone) / 1000) * c.fps) / c.fps) * 1000) })
  }
  once(`into_${act}`, flip)
  const last: Leg = { clip: act, flip }
  if (shot.creep && hero.clips[act]?.speed) {
    last.toX = x + shot.creep
    last.ms = wayMs(hero, act, shot.creep)
    x = last.toX
  }
  if (hero.clips[act]?.guest) {
    // The two of them, and then he stands and looks after the small one.
    legs.push({ ...last, ms: clipMs(hero, act) }, { clip: clipName(hero, 'idle'), flip })
    return { legs: settleIn(hero, legs), introMs, end: { x, flip, stance: poseOf(hero, clipName(hero, 'idle')) } }
  }
  // A move that plays once, and then there is still time: he does not hold his last picture, he goes on breathing.
  const c = hero.clips[act]
  const calm = c && !c.loop && (shot.next === undefined || shot.minMs - clipMs(hero, act) - clipMs(hero, `into_${act}`) > STILL_MS) ? calmAfter(hero, act, name) : null
  if (calm) {
    legs.push({ ...last, ms: clipMs(hero, act) })
    once(`out_${act}`, flip)
    once(`into_${calm}`, flip)
    legs.push({ clip: calm, flip })
    return { legs: settleIn(hero, legs, stance), introMs, end: { x, flip, stance: poseOf(hero, calm), act: calm } }
  }
  legs.push(last)
  return { legs, introMs, end: { x, flip, stance, act } }
}

// What he does after a move that plays once: he is glad for a while if it was a good one, and else he just stands there.
function calmAfter(hero: Actor, act: string, name: ShotName): string | null {
  const from = poseOf(hero, act)
  const fits = (clip: string) => hero.clips[clip]?.loop && (poseOf(hero, clip) === from || from === 'stand')
  const wanted = SHOTS[name].priority === NEWS ? ['glad', 'proud', 'idle', 'look'] : ['idle', 'look']
  return wanted.find(clip => fits(clip)) ?? null
}

// An idle that is not standing needs its way in.
function settleIn(hero: Actor, legs: Leg[], now = 'stand'): Leg[] {
  const last = legs.at(-1)
  const stance = last ? poseOf(hero, last.clip) : 'stand'
  const way = `enter_${stance}`
  if (!last || stance === now || !hero.clips[way]) return legs
  return [...legs.slice(0, -1), { clip: way, flip: last.flip ?? false, ms: clipMs(hero, way) }, last]
}

// How the body is held when a leg is over.
function stanceAfter(hero: Actor, leg: Leg): string {
  const [, way, name] = /^(enter|leave|into|out)_(.+)$/.exec(leg.clip) ?? []
  if (way === 'enter') return name ?? 'stand'
  if (way === 'leave') return 'stand'
  return poseOf(hero, name ?? leg.clip)
}

// What he is in the middle of comes to a good end first: a step to its next good frame, a jump to the ground.
// Answers that, and how he then stands there.
export function wayOut(hero: Actor, startX: number, legs: readonly Leg[], elapsed: number): { leg: Leg | null; from: Pose } {
  let x = startX
  let t = 0
  for (const [i, leg] of legs.entries()) {
    const isLast = i === legs.length - 1
    const ms = leg.ms ?? 0
    const c = hero.clips[leg.clip]
    if (!isLast && elapsed >= t + ms) {
      x = leg.toX ?? x
      t += ms
      continue
    }
    const flip = leg.flip ?? false
    const gone = Math.max(0, elapsed - t)
    const played = gone + (leg.skip ?? 0)
    const rate = leg.rate ?? 1
    const from: Pose = { x, flip: leg.clip === 'turn' ? !flip : flip, stance: stanceAfter(hero, leg) }
    const goes = [clipName(hero, 'go'), clipName(hero, 'sprint'), clipName(hero, 'fetch')]
    const lead = /^into_(.+)$/.exec(leg.clip)?.[1]
    if (lead && !leg.back) from.act = lead
    else if (!lead && !/^(enter|leave|out)_|^turn$/.test(leg.clip) && (!goes.includes(leg.clip) || hero.clips[`out_${leg.clip}`]) && !c?.guest) from.act = leg.clip
    if (!c) return { leg: null, from: { ...from, x: leg.toX ?? x } }
    const rest = (ms_: number, more: Partial<Leg> = {}): Leg | null =>
      ms_ > 40 ? { clip: leg.clip, flip, skip: Math.round(played), ms: Math.round(ms_), ...(leg.back ? { back: true } : {}), ...(leg.rate ? { rate } : {}), ...more } : null

    if (!c.loop) return { leg: rest(clipMs(hero, leg.clip) - played), from }
    const fps = c.fps * rate
    const outs = c.outs ?? [0]
    let stop = Math.ceil((played / 1000) * fps - 0.01)
    while (!outs.includes(stop % c.frames)) stop++
    const left = (stop / fps) * 1000 - played
    if (leg.toX === undefined || (ms > 0 && gone >= ms)) return { leg: rest(left), from: { ...from, x: leg.toX ?? x } }
    // What he carries, he brings home first. He hurries.
    if (leg.clip === 'fetch' && hero.clips.out_fetch) {
      const quick = Math.max(rate, 1.6)
      const way = wayMs(hero, 'fetch', leg.toX - placeAt(x, [leg], gone), quick)
      return { leg: { clip: 'fetch', flip, toX: leg.toX, skip: Math.round((played * rate) / quick), ms: way, rate: quick }, from: { ...from, x: leg.toX } }
    }
    // On the way: he takes this step to its end.
    const speed = (leg.toX - x) / Math.max(1, ms)
    const at = Math.round(x + speed * gone)
    const to = gone + left >= ms ? leg.toX : Math.round(at + speed * left)
    const step = to === at ? null : rest(left, { toX: to })
    return { leg: step, from: { ...from, x: step ? to : at } }
  }
  return { leg: null, from: { x, flip: false, stance: 'stand' } }
}

// Where he is right now.
export function placeAt(startX: number, legs: readonly Leg[], elapsed: number): number {
  let x = startX
  let t = 0
  for (const leg of legs) {
    const ms = leg.ms ?? 0
    if (elapsed < t + ms && leg.toX !== undefined) return Math.round(x + ((leg.toX - x) * Math.max(0, elapsed - t)) / ms)
    x = leg.toX ?? x
    t += ms
  }
  return x
}

export const START: Live = {
  shot: 'rest', caption: '', startX: SHOTS.rest.x, legs: [{ clip: 'idle' }], startedAt: 0, until: 0, pending: null,
}

// Plays it now, whatever was on.
export function play(hero: Actor, live: Live, req: Request, now: number): Live {
  const elapsed = now - live.startedAt
  const { leg, from } = wayOut(hero, live.startX, live.legs, elapsed)
  const { legs, introMs } = choreograph(hero, from, req.shot)
  const all = leg ? [leg, ...legs] : legs
  // A clip that plays once is never cut: the shot lasts at least as long as it does.
  const act = clipName(hero, SHOTS[req.shot].clip)
  const c = hero.clips[act]
  const own = (c && !c.loop ? clipMs(hero, act) : 0) + clipMs(hero, `into_${act}`)
  const until = now + (leg?.ms ?? 0) + introMs + Math.max(SHOTS[req.shot].minMs, own)
  return { ...req, startX: placeAt(live.startX, live.legs, elapsed), legs: all, startedAt: now, until, pending: null }
}

// Something happened. It plays now, waits for the current shot, or loses to a better one that waits.
export function request(hero: Actor, live: Live, req: Request, now: number): Live {
  const wanted = SHOTS[req.shot].priority
  // The same work again: keep the shot, change the words.
  if (req.shot === live.shot && SHOTS[req.shot].next === undefined) return { ...live, caption: req.caption, pending: null }
  if (now >= live.until || wanted > SHOTS[live.shot].priority) return play(hero, live, req, now)
  if (live.pending && SHOTS[live.pending.shot].priority > wanted) return live
  return { ...live, pending: req }
}

// The current shot has had its time: play what waits, else what follows, else hold.
export function advance(hero: Actor, live: Live, now: number): Live {
  if (now < live.until) return live
  if (live.pending) return play(hero, live, live.pending, now)
  const next = live.next ?? SHOTS[live.shot].next
  return next ? play(hero, live, { shot: next, caption: next === 'think' ? 'Thinking' : next === 'rest' ? '' : live.caption }, now) : live
}

// When advance() has something to do, or null.
export function wakeAt(live: Live): number | null {
  return live.pending || SHOTS[live.shot].next ? live.until : null
}
