// The strip in the launch film, drawn by the plugin's own code: what Claude does goes in, and the drawings that the plugin
// would show come out, each with the moment it starts. Run: bun strip.ts <out.json> <later: [[second, file of a character]]>
import { advance, play, request, START, wakeAt } from '../../../../plugin/hooks/director.ts'
import { EMPTY, runaway, settle } from '../../../../plugin/hooks/flock.ts'
import { openCharacter, openPlace } from '../../../../plugin/hooks/pack.ts'
import type { Cast } from '../../../../plugin/hooks/pack.ts'
import { liveScene } from '../../../../plugin/hooks/scenes.ts'
import { smallParts } from '../../../../plugin/hooks/small.ts'
import { composeHelper, composeScene } from '../../../../plugin/hooks/stage.ts'
import type { Time } from '../../../../plugin/hooks/stage.ts'
import type { Live, ShotName, SmallAct, World } from '../../../../plugin/types'

const packs = `${import.meta.dir}/../../../../plugin/packs/`
const load = async (n: string) => new Uint8Array(await Bun.file(packs + n).arrayBuffer())
const char = openCharacter(await load('otter.char'))
const cast: Cast = { char, place: openPlace(await load(`${char.info.scene}.scene`)) }
const { hero, helper } = char.info
const land = { left: 0, width: 336 }

type Event = { at: number; shot?: ShotName; world?: (w: World, now: number) => World; time?: Time }
const files = (...names: string[]) => (w: World, now: number) => settle({ ...w, files: names, isFilesDone: false }, now)
const home = (w: World, now: number) => settle({ ...w, isFilesDone: true }, now)

// Seconds of the session. What Claude does and when is written for the film. What Nori makes of it is not, and he takes his
// time: the film cuts out some of it (CUTS in page.html).
export const DAY: Event[] = [
  { at: 0, shot: 'rest' },
  { at: 2.2, shot: 'prompt' },
  { at: 6, shot: 'search' },
  { at: 12, shot: 'edit' },
  { at: 12.2, world: files('checkout.ts') },
  { at: 20, shot: 'test' },
  { at: 23, time: 'golden' },
  { at: 26, shot: 'testsFail', world: runaway },
  { at: 33, shot: 'edit' },
  { at: 40, shot: 'testsPass', world: home },
  { at: 47, time: 'night' },
  { at: 47.5, shot: 'done' },
]

type Strip = { from: number; at: number; svg: string; shot: string; time: Time; fades: boolean }
const strips: Strip[] = []
let live: Live = { ...START, startX: 100 } // he was here before
let world = EMPTY
let time: Time = 'day'
const show = (now: number, fades = false) => {
  strips.push({ from: now, at: Math.max(live.startedAt, world.changedAt), svg: composeScene(liveScene(cast, live, world, time), cast, 1, land), shot: live.shot, time, fades })
  let t = live.startedAt
  console.log((now / 1000).toFixed(1), live.shot, time, 'x', live.startX, live.legs.map(l => `${l.clip}${l.flip ? '<' : ''}${l.toX !== undefined ? `>${l.toX}` : ''}@${((t += l.ms ?? 0) / 1000).toFixed(1)}`).join(' '), live.pending ? `(waits: ${live.pending.shot})` : '')
}
const timer = (until: number) => {
  for (let at = wakeAt(live); at !== null && at < until; at = wakeAt(live)) { live = advance(hero, live, at); show(at) }
}
for (const e of DAY) {
  const now = e.at * 1000
  timer(now)
  if (e.time) time = e.time
  if (e.world) world = e.world(world, now)
  if (e.shot) live = request(hero, live, { shot: e.shot, caption: '' }, now)
  show(now, Boolean(e.time))
}
timer(60_000)

const SMALL: [number, SmallAct][] = [[2.3, 'think'], [4.44, 'hurry'], [6.67, 'write'], [10, 'hurry'], [12.4, 'think'], [15.9, 'write'], [16.7, 'hurry'], [17.78, 'tell']] // seconds of the film
const small = SMALL.map(([at, act], i) => { const { parts, sign } = smallParts(helper, act, SMALL[i - 1]?.[1] ?? null); return { from: at * 1000, svg: composeHelper(cast, parts, 0, sign) } })
for (const [at, file] of JSON.parse(process.argv[3]!) as [number, string][]) { // while Claude draws the next one
  const other = openCharacter(new Uint8Array(await Bun.file(file).arrayBuffer()))
  const { parts, sign } = smallParts(other.info.helper, 'write', null)
  small.push({ from: at * 1000, svg: composeHelper({ ...cast, char: other }, parts, 0, sign) })
}
await Bun.write(process.argv[2]!, JSON.stringify({ land, strips, small }))
