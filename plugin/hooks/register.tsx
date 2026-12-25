// Mofu. Session events go in; the band above the prompt and the spinner come out.
// The decisions are in the plain modules next to this file. This one holds the hooks, the clock and the store.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Prefs, ShotName, World } from '../types'
import { advance, request, START, wakeAt } from './director'
import { faceCells, faceFor } from './face'
import { addPup, EMPTY, helperLine, newTurn, pupDone, runaway, running, sendOff, settle } from './flock'
import { HABITS, nextHabit } from './body'
import { AWAY_MS, deedOf, meanwhile, NUDGES, RELIEF_MS, SHOT_OF } from './mind'
import type { Deed } from './mind'
import { BEAT_MS, pictureAt } from './motor'
import { clipName, colourOf, openCharacter, openPlace, picture, pngOf, utf8 } from './pack'
import type { Cast } from './pack'
import { readGit, readTests } from './results'
import { composePlanet, lonOf, PLANET, wayRound } from './planet'
import type { Dweller, Globe } from './planet'
import { DEMO_LENGTH, demoAt, demoStep, liveScene, meeting, settledAt, timeOfDay } from './scenes'
import { nextLook, smallAct, smallParts } from './small'
import { composeHelper, composePortrait, composeScene, composeSmall, landFor, scaleFor, TILE } from './stage'

const DEFAULTS: Prefs = { isHidden: false, hasMet: false, character: 'collie', roomIn: '' }

const liveAtom = atom({ plugin: 'mofu', key: 'live' } as const, START)
const worldAtom = atom({ plugin: 'mofu', key: 'world' } as const, EMPTY)
const prefsAtom = atom({ plugin: 'mofu', key: 'prefs' } as const, DEFAULTS)
const slowAtom = atom({ plugin: 'mofu', key: 'isSlow' } as const, false)
const choosingAtom = atom({ plugin: 'mofu', key: 'isChoosing' } as const, false)
const lonAtom = atom({ plugin: 'mofu', key: 'lon' } as const, null)
const ownAtom = atom({ plugin: 'mofu', key: 'ownAt' } as const, 0)
const smallAtom = atom({ plugin: 'mofu', key: 'small' } as const, { act: 'think', since: 0, before: null })
const beatAtom = atom({ plugin: 'mofu', key: 'beat' } as const, 0)
const demoAtom = atom({ plugin: 'mofu', key: 'demoState' } as const, null)

const ASK_MS = 10 * 60_000 // this long he waits for you with all he has, and then a little slower
const UNSEEN_MS = 4000 // the chat did not come for the new picture: nobody sees it
const FOLLOW_MS = 1000 // how soon a choice in the side bar is seen here

// A reload starts these over; the state above stays.
let shotTimer: { cancel: () => void } | null = null
let slowTimer: { cancel: () => void } | null = null
let beatTimer: { cancel: () => void } | null = null
let demoTimer: { cancel: () => void } | null = null
let followTimer: { cancel: () => void } | null = null
let isBusy = false

// The character and its scene, read once. A file that cannot be used leaves the last good one, or Moss the collie.
let cast: Cast | null = null
async function castOf($: EngineInterface): Promise<Cast> {
  const { character } = await read($, prefsAtom)
  if (cast?.char.info.id === character) return cast
  try {
    cast = await loadCast($, character)
  } catch (e) {
    $.ui.toast(`"${character}" cannot come: ${e instanceof Error ? e.message : 'the file cannot be read'}.`)
    cast ??= await loadCast($, DEFAULTS.character)
    // Also in the file: it is read every second, and would ask for the same one again.
    await setPrefs($, { character: cast.char.info.id })
  }
  return cast
}

async function folders($: EngineInterface): Promise<string[]> {
  const own = await dataDir($)
  return [`${$.plugin.root}/packs`, ...(own ? [`${own}/characters`] : [])]
}

async function packFile($: EngineInterface, name: string): Promise<Uint8Array> {
  for (const folder of await folders($)) {
    const path = `${folder}/${name}`
    if (!(await $.fs.exists(path))) continue
    const { base64 } = await $.fs.read(path, { as: 'bytes' })
    return (Uint8Array as unknown as { fromBase64: (text: string) => Uint8Array }).fromBase64(base64)
  }
  throw new Error(`there is no file ${name}`)
}

async function loadCast($: EngineInterface, id: string): Promise<Cast> {
  const char = openCharacter(await packFile($, `${id}.char`))
  char.info.id = id // what the file is called is what counts: somebody may have renamed it
  const { scene, near, moves } = char.info
  try {
    return { char, place: openPlace(await packFile($, `${scene}.scene`)) }
  } catch (e) {
    if (FIRST.includes(id)) throw e
    return { char, place: openPlace(await packFile($, `${near && near !== scene ? near : moves === 'swims' ? 'cove' : 'farm'}.scene`)) }
  }
}

// Everyone there is to pick from, with a face and a smile. Read when somebody wants to see them, and again after a change
// in the folder of your own characters.
type Entry = { id: string; name: string; face: string; smile: string; isOwn: boolean; isDraft: boolean; dweller: Dweller }
// The way round the planet (packs/planet.json), so that every list goes the way that it turns.
const FIRST = ['collie', 'golden', 'cat', 'samoyed', 'dolphin', 'bird', 'otter']
const FACE_SCALE = 4 / 3
let roster: Promise<Entry[]> | null = null
async function readRoster($: EngineInterface): Promise<Entry[]> {
  const rank = (id: string) => (FIRST.includes(id) ? FIRST.indexOf(id) : FIRST.length)
  const ids = (await characters($)).sort((a, b) => rank(a) - rank(b) || a.localeCompare(b))
  const all = await Promise.all(ids.map(async (id): Promise<Entry | null> => {
    try {
      const char = openCharacter(await packFile($, `${id}.char`))
      const plain = () => composeSmall({ char }, 'idle', 0, 2 / 3)
      const isOwn = !FIRST.includes(id)
      const isDraft = char.info.draft === true
      return { id, name: char.info.name, isOwn, isDraft, dweller: { id, isOwn, isDraft, ...looksOf(char), ground: isOwn ? await groundOf($, char.info.scene) : '' }, face: composePortrait(char.info, false, FACE_SCALE) ?? plain(), smile: composePortrait(char.info, true, FACE_SCALE) ?? plain() }
    } catch {
      return null // A broken file is not on the list. /mofu and its name says what is wrong.
    }
  }))
  return all.filter(c => c !== null)
}

// How somebody looks on the planet: breathing, and as a head on a moon.
function looksOf(char: Cast['char']): Pick<Dweller, 'strip' | 'head'> {
  const { hero, faces } = char.info
  const clip = hero.clips[clipName(hero, 'idle')]
  if (!clip) throw new Error('there is no picture of them')
  const [w, h] = clip.frame ?? hero.frame
  const [ax, ay] = clip.anchor ?? hero.anchor
  const f = faces?.portrait ?? faces?.neutral
  return {
    strip: { png: picture(char, clip, 'day'), frames: clip.frames, fps: clip.fps, w, h, ax, ay },
    head: f ? { png: (pngOf(f.w, f.h, f.colours, f.rows) as Uint8Array & { toBase64: () => string }).toBase64(), w: f.w, h: f.h } : null,
  }
}
// A moon has the colour of the land that was drawn for it.
async function groundOf($: EngineInterface, scene: string): Promise<string> {
  try {
    const place = openPlace(await packFile($, `${scene}.scene`))
    const field = place.info.pics?.[place.info.layers[3] ?? '']
    return field ? colourOf(place, field) : '#8c96c8'
  } catch {
    return '#8c96c8'
  }
}

// The planet of /mofu choose. Without its file there are the faces, as before.
let globe: Promise<Globe | null> | null = null
const readGlobe = async ($: EngineInterface): Promise<Globe | null> => {
  try {
    return JSON.parse(utf8(await packFile($, 'planet.json'))) as Globe
  } catch {
    return null
  }
}
// It turns to somebody in a few drawings, one after the other. A new choice on the way begins where it is.
const TURN_MS = 110
let turnTimer: { cancel: () => void } | null = null
let turnsTo: number | null = null
// The land that is in front now. Drawing reads it and never writes state: the clock does, and each step is drawn again.
let front: number | null = null
function turnPlanet($: EngineInterface, to: number): { lon: number; isTurning: boolean } {
  if (front === null) front = turnsTo = to
  if (to !== turnsTo) {
    turnsTo = to
    turnTimer?.cancel()
    const way = wayRound(front, to)
    const step = (i: number) => {
      turnTimer = $.clock.after(TURN_MS, () => {
        front = i < way.length - 1 ? (way[i] ?? to) : to
        void update($, lonAtom, () => front)
        if (i < way.length - 1) step(i + 1)
      })
    }
    step(0)
  }
  return { lon: front, isTurning: front !== to }
}

// Somebody drew a character, changed it or took it away: `/mofu draw`, or a file that was put there by hand.
let ownFiles: string | null = null
async function lookAtOwn($: EngineInterface) {
  const dir = await dataDir($)
  const folder = `${dir}/characters`
  const files = dir && (await $.fs.exists(folder)) ? (await $.fs.list(folder)).filter(f => /\.(char|scene)$/.test(f.name)).map(f => `${f.name} ${f.size} ${f.mtimeMs}`).sort() : []
  const now = files.join('\n')
  const before = ownFiles
  ownFiles = now
  if (before === null || before === now) return
  roster = null
  await update($, ownAtom, n => n + 1)
  const id = cast?.char.info.id
  const filesOf = (all: string) => all.split('\n').filter(f => f.startsWith(`${id}.`)).join()
  if (!id || FIRST.includes(id) || !filesOf(now).includes('.char ') || filesOf(before) === filesOf(now)) return
  // The one on the stage has a new drawing: the old clips may be gone.
  cast = null
  await castOf($)
  await update($, liveAtom, () => START)
  await cue($, 'hello', '')
}

// Another character comes on stage.
async function bring($: EngineInterface, id: string): Promise<string> {
  await setPrefs($, { character: id, isHidden: false })
  const { name } = (await castOf($)).char.info
  // A new body starts from its rest: the old one's clips may not exist here.
  await update($, liveAtom, () => START)
  await cue($, 'hello', '')
  return name
}

async function characters($: EngineInterface): Promise<string[]> {
  const found: string[] = []
  for (const folder of await folders($)) {
    if (!(await $.fs.exists(folder))) continue
    for (const { name } of await $.fs.list(folder)) {
      const id = /^([a-z0-9-]{1,40})\.char$/.exec(name)?.[1]
      if (id && !found.includes(id)) found.push(id)
    }
  }
  return found
}

// Plays a shot, or lets it wait its turn, and sets the timer for what follows.
async function cue($: EngineInterface, shot: ShotName, caption: string, next?: ShotName) {
  const now = await $.clock.now()
  const { hero } = (await castOf($)).char.info
  const before = await read($, liveAtom)
  const after = await update($, liveAtom, live => request(hero, live, { shot, caption, ...(next ? { next } : {}) }, now))
  if (after.startedAt !== before.startedAt || after.shot !== before.shot) await move($)
  await seeOff($)
  await arm($)
}

// The helpers who are done leave: at once, or after the hero has seen the last one.
async function seeOff($: EngineInterface) {
  const live = await read($, liveAtom)
  if (live.pending?.shot === 'care') return
  const now = await castOf($)
  await herd($, (w, at) => sendOff(w, now.char.info.helper, at, live.shot === 'care' ? meeting(now, live) : null))
}

// What Claude does now, since when, and how many tools run.
let doing: { deed: Deed; since: number } = { deed: 'think', since: 0 }
let tools = 0
let mode = ''
let nudges = 0
let lastAt = 0
let thoughtTimer: { cancel: () => void } | null = null

async function begin($: EngineInterface, deed: Deed, caption: string) {
  thoughtTimer?.cancel()
  if (doing.deed !== deed) recent = []
  doing = { deed, since: await $.clock.now() }
  await cue($, SHOT_OF[deed], caption)
}

// The small one follows at once: only what is over after a blink does not count.
const BLINK_MS = 250
let smallTimer: { cancel: () => void } | null = null
let toolAt = 0
function small($: EngineInterface, inMs = BLINK_MS) {
  smallTimer?.cancel()
  smallTimer = $.clock.after(inMs, () => void (async () => {
    if (!isBusy) return
    const now = await $.clock.now()
    const act = smallAct(mode, tools > 0, now - toolAt)
    if ((await read($, smallAtom)).act !== act) await update($, smallAtom, s => ({ act, since: now, before: s.act }))
    if (tools > 0) small($, nextLook(now - toolAt))
  })())
}

// No tool runs: Claude thinks, or writes. The working line says which. A short stop between two tools is none of these.
const INNER: Record<string, [Deed, string]> = { requesting: ['think', 'Thinking'], thinking: ['think', 'Thinking'], responding: ['tell', 'Answering'], 'tool-input': ['write', 'Writing'] }
function wonder($: EngineInterface, inMs: number) {
  thoughtTimer?.cancel()
  thoughtTimer = $.clock.after(inMs, () => void (async () => {
    const [deed, caption] = INNER[mode] ?? INNER.thinking!
    if (!isBusy || tools > 0 || (await read($, liveAtom)).shot === 'ask') return
    if (doing.deed !== deed) await begin($, deed, caption)
  })())
}

// The rest: since when, what he did in it, and whether anybody looks.
let restedAt = 0
let recent: string[] = []
let changedAt = 0 // when the picture became another one
let seenAt = 0 // when the chat last came for it
const isUnseen = (now: number) => changedAt > seenAt && now - changedAt > UNSEEN_MS

async function arm($: EngineInterface) {
  shotTimer?.cancel()
  shotTimer = null
  const live = await read($, liveAtom)
  const now = await $.clock.now()
  const at = wakeAt(live)
  if (live.shot !== 'rest' && !(live.shot in HABITS)) restedAt = 0
  if (live.shot !== 'ask' && live.shot !== 'nudge') nudges = 0
  if (at !== null) {
    shotTimer = $.clock.after(Math.max(1, at - now), () => void step($))
  } else if (live.shot === 'ask') {
    const inMs = NUDGES[nudges]
    if (inMs !== undefined) {
      shotTimer = $.clock.after(inMs, () => {
        nudges++
        void cue($, 'nudge', live.caption)
      })
    }
  } else if (isBusy) {
    // The same thing goes on. He does something meanwhile, and then goes back to it.
    const { shot, inMs } = meanwhile(doing.deed, now - doing.since, recent, Math.random)
    shotTimer = $.clock.after(inMs, () => {
      recent = [...recent, shot].slice(-3)
      void cue($, shot, live.caption, SHOT_OF[doing.deed])
    })
  } else if (live.shot === 'rest') {
    restedAt ||= now
    const { shot, inMs } = nextHabit((await castOf($)).char.info, now - restedAt, recent, Math.random)
    shotTimer = $.clock.after(Math.max(1, inMs), () => void habit($, shot))
  }
}

async function habit($: EngineInterface, shot: ShotName) {
  // Nobody sees this chat. He goes on as soon as somebody does.
  if (isUnseen(await $.clock.now()) && shot !== 'sleep') {
    shotTimer = null
    return
  }
  recent = [...recent, shot].slice(-3)
  await cue($, shot, '')
}

// Something is new in the picture. The chat moves it by itself, for hours if it must; only a long rest gets the slow way.
async function move($: EngineInterface) {
  slowTimer?.cancel()
  beatTimer?.cancel()
  await update($, slowAtom, () => false)
  const now = await $.clock.now()
  changedAt = now
  const live = await read($, liveAtom)
  if (live.shot !== 'sleep' && live.shot !== 'ask') return
  const settled = settledAt(await castOf($), live, await read($, worldAtom)) - now
  slowTimer = $.clock.after(Math.max(1, settled + (live.shot === 'ask' ? ASK_MS : 3000)), () => void (async () => {
    await update($, slowAtom, () => true)
    await beat($)
  })())
}

async function beat($: EngineInterface) {
  beatTimer?.cancel()
  beatTimer = null
  if (!(await read($, slowAtom))) return
  const now = await $.clock.now()
  if (isUnseen(now)) return // the drawing itself starts it again
  if (changedAt <= seenAt) changedAt = now
  await update($, beatAtom, n => (n + 1) % 1_000_000)
  beatTimer = $.clock.after(BEAT_MS, () => void beat($))
}

// The chat comes for the picture: somebody sees it. What stopped because nobody did goes on.
async function seen($: EngineInterface, isSlow: boolean) {
  const now = await $.clock.now()
  const wasUnseen = isUnseen(now)
  seenAt = now
  if (!wasUnseen) return
  if (isSlow && !beatTimer) beatTimer = $.clock.after(BEAT_MS, () => void beat($))
  if (!shotTimer) shotTimer = $.clock.after(1000, () => void arm($))
}

async function step($: EngineInterface) {
  const now = await $.clock.now()
  const { hero } = (await castOf($)).char.info
  await update($, liveAtom, live => advance(hero, live, now))
  await move($)
  await seeOff($)
  await arm($)
}

async function setPrefs($: EngineInterface, change: Partial<Prefs>) {
  const prefs = await update($, prefsAtom, p => ({ ...p, ...change }))
  const dir = await dataDir($)
  if (!dir) return
  // By a second file and a rename, so the side bar never reads half of it.
  await $.fs.write(`${dir}/settings.json.new`, JSON.stringify(prefs, null, 2) + '\n')
  await $.fs.rename(`${dir}/settings.json.new`, `${dir}/settings.json`)
}

// What was chosen, here or in the side bar of VS Code: both use this file. A file that cannot be read changes nothing.
async function readPrefs($: EngineInterface): Promise<Partial<Prefs>> {
  const dir = await dataDir($)
  const path = `${dir}/settings.json`
  if (!dir || !(await $.fs.exists(path))) return {}
  try {
    const { character, isHidden, hasMet, roomIn } = JSON.parse(await $.fs.read(path)) as Record<string, unknown>
    return {
      ...(typeof character === 'string' && /^[a-z0-9-]{1,40}$/.test(character) ? { character } : {}),
      ...(typeof isHidden === 'boolean' ? { isHidden } : {}),
      ...(typeof hasMet === 'boolean' ? { hasMet } : {}),
      ...(typeof roomIn === 'string' ? { roomIn } : {}),
    }
  } catch {
    return {}
  }
}

// Somebody else was picked in the side bar, or in another session.
async function follow($: EngineInterface) {
  await lookAtOwn($)
  const now = await read($, prefsAtom)
  const next = { ...now, ...(await readPrefs($)) }
  if (next.character === now.character && next.isHidden === now.isHidden && next.hasMet === now.hasMet && next.roomIn === now.roomIn) return
  await update($, prefsAtom, () => next)
  if (next.character === now.character) return
  await castOf($)
  await update($, liveAtom, () => START)
  await cue($, 'hello', '')
}

async function demoGo($: EngineInterface, i: number) {
  demoTimer?.cancel()
  demoTimer = null
  const now = await castOf($)
  const at = await $.clock.now()
  const demo = await update($, demoAtom, before => demoAt(now, i > 0 ? before : null, i, at))
  const step = demoStep(now, i)
  if (demo && step) demoTimer = $.clock.after(step.ms, () => void demoGo($, i + 1))
}

const baseName = (path: string) => path.split(/[\\/]/).at(-1) || path
const short = (text: string, most = 60) => {
  const line = text.replace(/\s+/g, ' ').trim()
  return line.length > most ? `${line.slice(0, most - 1)}…` : line
}
const hostOf = (url: string) => /^https?:\/\/([^/:?#]+)/.exec(url)?.[1] ?? 'the web'

// What the hero does for a tool, and the words for it. Claude Code says the same in the chat, so nobody sees the
// words here: they are for who hears the picture.
function shotFor(tool: string, input: Record<string, unknown>, helper: string): { deed: Deed; shot: ShotName; caption: string } {
  const text = (key: string) => (typeof input[key] === 'string' ? (input[key] as string) : '')
  const by = (deed: Deed, caption: string) => ({ deed, shot: SHOT_OF[deed], caption })
  switch (tool) {
    case 'Read':
      return by('read', `Reading ${baseName(text('file_path'))}`)
    case 'Grep':
    case 'Glob':
      return by('search', `Looking for ${short(text('pattern'), 40)}`)
    case 'Edit':
    case 'Write':
      return by('edit', `Working on ${baseName(text('file_path'))}`)
    case 'NotebookEdit':
      return by('edit', `Working on ${baseName(text('notebook_path'))}`)
    case 'Bash':
    case 'PowerShell':
      return deedOf(text('command')) === 'test' ? by('test', 'Running the tests') : by(deedOf(text('command')), short(text('description')) || 'Running a command')
    case 'WebSearch':
      return by('web', `Searching the web for ${short(text('query'), 40)}`)
    case 'WebFetch':
      return by('web', `Fetching from ${hostOf(text('url'))}`)
    case 'Agent':
      return by('agent', `Sending a ${helper}: ${short(text('description'), 40) || 'a side job'}`)
    case 'AskUserQuestion':
    case 'ExitPlanMode':
      return by('ask', 'Waiting for you')
  }
  const server = /^mcp__(.+?)__/.exec(tool)?.[1]
  return server ? by('web', `Asking ${short(server.replace(/^claude_ai_|^plugin_/, '').replace(/_/g, ' '), 30)}`) : by('think', 'Thinking')
}

// Changes the flock or the pups, and lets the picture show it.
async function herd($: EngineInterface, change: (world: World, now: number) => World): Promise<World> {
  const now = await $.clock.now()
  const before = await read($, worldAtom)
  const after = await update($, worldAtom, w => change(w, now))
  if (after.changedAt !== before.changedAt) await move($)
  return after
}

async function fileChanged($: EngineInterface, path: string) {
  await herd($, (w, now) => settle({ ...w, files: w.files.includes(path) ? w.files : [...w.files, path], isFilesDone: false }, now))
}

// A command finished: tests and git news, from its own output.
async function commandDone($: EngineInterface, command: string, output: string, hasWorked: boolean): Promise<boolean> {
  const run = deedOf(command) === 'test' ? readTests(output) : null
  const { words } = (await castOf($)).char.info
  if (run) {
    const isGreen = run.failed === 0 && hasWorked && run.passed > 0
    if (isGreen) await herd($, (w, at) => settle({ ...w, isFilesDone: true }, at))
    if (run.failed > 0) {
      await herd($, runaway)
      await cue($, 'testsFail', `${run.failed} of ${run.failed + run.passed} tests failing`)
      return true
    }
    if (isGreen) {
      await cue($, 'testsPass', run.passed === 1 ? `1 test passed. ${words.pass}` : `All ${run.passed} tests passed. ${words.pass}`)
      return true
    }
  }
  const news = hasWorked ? readGit(command) : null
  if (news === 'merged') await cue($, 'merged', `Merged. ${words.merged}`)
  if (news === 'pushed') await cue($, 'pushed', 'Pushed')
  return news !== null
}

async function dataDir($: EngineInterface): Promise<string | null> {
  const home = (await $.env.get('HOME')) ?? (await $.env.get('USERPROFILE'))
  return home ? `${home}/.claude/mofu` : null
}

// /mofu draw: Claude draws a new character. The guide and the tool come with the plugin.
const DRAW_HELP = 'Say who you want, like this: /mofu draw a red fox with a green scarf. To change one of yours, say its name and what to change.'
async function drawing($: EngineInterface, wish: string): Promise<string> {
  if (!wish) return DRAW_HELP
  const kit = `${$.plugin.root}/draw`
  const own = (await (roster ??= readRoster($))).filter(c => c.isOwn).map(c => `${c.name} (${c.id})`)
  const text = [
    `Draw a character for Mofu. This is what I want: ${wish}`,
    `Read ${kit}/GUIDE.md first and follow it to the end. The tool is ${kit}/draw.py. ${kit}/example/miso.py is a whole character, and ${kit}/example/village.py is a whole world.`,
    own.length ? `I have these characters of my own already: ${own.join(', ')}. If I mean one of them, change it.` : '',
  ].filter(Boolean).join('\n\n')
  await setPrefs($, { isHidden: false })
  const sent = { text, asUser: true } as const
  try {
    await $.prompt.submit({ ...sent, consent: 'Typed /mofu draw' })
  } catch {
    // Not typed by a person at this machine. Then it waits until this command is over, and starts a turn like any other.
    $.clock.after(50, () => void $.prompt.submit(sent).catch(() => $.ui.toast('Claude did not get the wish. Please type /mofu draw again.')))
  }
  return 'Claude draws it now. First you see one picture above the prompt, and you say yes or what to change. Then comes a world of its own, and you say yes again. Then come all the moves. This takes a while, and it uses your Claude limit like any other long task.'
}

// /mofu hides or shows. /mofu choose opens the row of faces. /mofu and a name brings another character.
async function command($: EngineInterface, args: string): Promise<string> {
  const wish = /^draw(?:\s+([\s\S]*))?$/i.exec(args.trim())
  if (wish) return drawing($, (wish[1] ?? '').trim())
  const verb = args.trim().toLowerCase()
  if (verb === 'choose') {
    await update($, choosingAtom, () => true)
    await setPrefs($, { isHidden: false })
    return `Pick one above the prompt, or type /mofu and a name: ${(await (roster ??= readRoster($))).filter(c => !c.isDraft).map(c => c.name).join(', ')}. Or let Claude draw a new one: /mofu draw a red fox with a green scarf.`
  }
  if (verb) {
    const all = await characters($)
    // By what the file is called, or by the name they go by.
    const id = all.includes(verb) ? verb : (await (roster ??= readRoster($))).find(c => c.name.toLowerCase() === verb)?.id
    if (!id) return `/mofu hides or shows. /mofu choose shows all the faces. /mofu draw makes a new one. Characters: ${all.map(c => `/mofu ${c}`).join(', ')}.`
    return `${await bring($, id)} is here.`
  }
  const isHidden = !(await read($, prefsAtom)).isHidden
  await setPrefs($, { isHidden })
  const { name } = (await castOf($)).char.info
  return isHidden ? `${name} is out of sight. /mofu undoes that.` : `${name} is back.`
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const prefs = await readPrefs($)
    await update($, prefsAtom, () => ({ ...DEFAULTS, ...prefs }))
    followTimer?.cancel()
    await lookAtOwn($).catch(() => undefined) // how the folder is now: only what changes from here on is news
    followTimer = $.clock.every(FOLLOW_MS, () => void follow($).catch(() => undefined))
    await update($, demoAtom, () => null)
    await update($, choosingAtom, () => false)
    await $.command.register({ name: 'mofu', description: 'Hide your companion, or call it back. /mofu choose: pick another one. /mofu draw: let Claude draw a new one.', argumentHint: '[choose | draw a red fox with a green scarf]' })
    // After an update the state may name clips that are gone.
    const { hero } = (await castOf($)).char.info
    await update($, liveAtom, live => (live.legs.every(leg => hero.clips[leg.clip]) ? live : START))
    if ((await read($, liveAtom)).startedAt === 0) await cue($, 'hello', '')
    else {
      // The timers of before are gone. Without a new one the chat would go on painting a picture that has long come to rest.
      await move($)
      await arm($)
    }
    return next(e)
  })

  on('command.run', { command: 'mofu' }, async ($, e) => ({ text: await command($, e.args) }))

  on('turn.start', async ($, e, next) => {
    if (e.agentId) {
      const id = e.agentId
      const { helper } = (await castOf($)).char.info
      await herd($, (w, now) => addPup(w, helper, id, now))
      return next(e)
    }
    isBusy = true
    tools = 0
    mode = ''
    const now = await $.clock.now()
    const wasAway = lastAt > 0 && now - lastAt > AWAY_MS
    lastAt = now
    recent = []
    doing = { deed: 'think', since: now }
    await update($, smallAtom, () => ({ act: 'think' as const, since: now, before: null }))
    await herd($, newTurn)
    await cue($, wasAway ? 'welcome' : 'prompt', 'On it')
    return next(e)
  })

  on('tool.call', async ($, e, next) => {
    const input = e as unknown as Record<string, unknown>
    const isMain = !e.agentId
    const { deed, caption } = shotFor(e.tool, input, (await castOf($)).char.info.words.helper[0])
    const from = await $.clock.now()
    if (isMain) {
      if (tools++ === 0) toolAt = from
      small($)
      await begin($, deed, caption)
    }

    const answer = await next(e).finally(() => {
      if (isMain) {
        tools = Math.max(0, tools - 1)
        small($)
      }
    })
    const took = (await $.clock.now()) - from
    if (isMain && tools === 0) wonder($, 2500)

    if (answer.deny !== undefined) return answer
    if (e.tool === 'Bash' || e.tool === 'PowerShell') {
      const r = answer.result as { stdout?: string; stderr?: string; backgroundTaskId?: string } | string | null
      const output = answer.isError || typeof r === 'string' || !r ? (answer.text ?? String(r ?? '')) : `${r.stdout ?? ''}\n${r.stderr ?? ''}`
      const isInBackground = typeof r === 'object' && r !== null && r.backgroundTaskId !== undefined
      if (isMain && !isInBackground && (await commandDone($, e.command, output, !answer.isError))) return answer
    }
    if (answer.isError) {
      if (isMain) await cue($, 'error', 'That did not work')
      return answer
    }
    if (e.tool === 'Edit' || e.tool === 'Write') {
      const r = answer.result as { filePath?: string; staged?: boolean }
      if (!r.staged) await fileChanged($, r.filePath ?? e.file_path)
    } else if (e.tool === 'NotebookEdit') {
      await fileChanged($, e.notebook_path)
    }
    if (isMain && took > RELIEF_MS && deed !== 'ask' && deed !== 'agent') await cue($, 'relief', 'That is done')
    return answer
  }).catch(($, e, next) => next(e))

  on('session.state', async ($, e, next) => {
    if (e.status === 'waiting') await cue($, 'ask', e.waitingFor === 'permission prompt' ? 'Waiting for your OK' : 'Waiting for you')
    else if (e.status === 'busy' && (await read($, liveAtom)).shot === 'ask') await cue($, 'think', 'Thinking')
    return next(e)
  })

  on('session.compact', async ($, e, next) => {
    if (e.trigger !== 'precompute') await cue($, 'compact', `${(await castOf($)).char.info.words.compact}: compacting`)
    return next(e)
  }).catch(($, e, next) => next(e))

  on('turn.complete', async ($, e, next) => {
    if (e.agentId) {
      const id = e.agentId
      const before = running(await read($, worldAtom))
      const after = await herd($, w => pupDone(w, id))
      if (before && !running(after)) await cue($, 'care', `The ${(await castOf($)).char.info.words.helper[0]} is back`, isBusy ? 'think' : 'rest')
      else await seeOff($)
      return next(e)
    }
    isBusy = false
    tools = 0
    thoughtTimer?.cancel()
    lastAt = await $.clock.now()
    recent = []
    const hasAnswered = e.reason === 'answer'
    await herd($, (w, now) => settle({ ...w, isFilesDone: hasAnswered || w.isFilesDone }, now))
    await cue($, hasAnswered ? 'done' : 'stopped', '')

    // They have seen him at work now: the welcome does not stay in the way.
    if (!(await read($, prefsAtom)).hasMet) await setPrefs($, { hasMet: true })
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const prefs = await read($, prefsAtom)
    if (e.props.hasSurvey || prefs.isHidden) return next(e)
    const now = await castOf($)
    const { name, about, words: own } = now.char.info
    const live = await read($, liveAtom)
    const world = await read($, worldAtom)
    const isSlow = await read($, slowAtom)
    if (isSlow) await read($, beatAtom)
    await seen($, isSlow)
    const demo = await read($, demoAtom)
    const scene = demo ? demoStep(now, demo.i) : undefined
    // On the first run, and when /mofu choose asks for it.
    const isPicking = (!prefs.hasMet || (await read($, choosingAtom))) && !scene
    await read($, ownAtom)
    const everyone = isPicking ? (await (roster ??= readRoster($))).filter(c => !c.isDraft || c.id === now.char.info.id) : []
    const seven = everyone.filter(c => !c.isOwn)
    const yours = everyone.filter(c => c.isOwn)
    const done = async () => {
      await update($, choosingAtom, () => false)
      await setPrefs($, { hasMet: true })
    }
    const hello = [`Hi, I'm ${name}.`, about].filter(Boolean).join(' ')
    // Only the demo explains itself. At work the picture is enough.
    const story = demo && scene ? `${demo.i + 1}/${DEMO_LENGTH} ${scene.caption}` : ''
    // It begins with "Mofu": the side bar's style rules know the picture by it.
    const alt = [`Mofu: ${name}.`, story || [live.caption, helperLine(world, own.helper)].filter(Boolean).join(' · ')].filter(Boolean).join(' ')

    if (e.surface === 'terminal') {
      const { Box, Button, Raster, Text } = $.ui.resolve(e)
      const { maxRows, bodyColumns } = e.props
      // Everything has room, or a small face and only what is needed. In most windows it is the second.
      const isRoomy = maxRows >= 22 && bodyColumns >= 64
      const face = bodyColumns < 44 ? null : faceCells(now.char.info, faceFor(live.shot), isRoomy ? 99 : Math.min(maxRows, isPicking ? 9 : maxRows >= 18 ? 99 : 9))
      if (!face && !isPicking) return next(e)
      const names = (list: Entry[]) => (
        <Box flexWrap="wrap" gap={1}>
          {list.map(c => (
            <Button key={`pick-${c.id}`} label={c.name} variant={c.id === now.char.info.id ? 'primary' : 'secondary'} onPress={() => bring($, c.id)} />
          ))}
        </Box>
      )
      const cells = face ? (new Uint8Array(face.cells.buffer) as Uint8Array & { toBase64: () => string }).toBase64() : ''
      return (
        <Box gap={2} alignItems="flex-end">
          {face && <Raster key="face" columns={face.columns} rows={face.rows} cells={cells} />}
          {isPicking && (
            <Box flexDirection="column" flexGrow={1}>
              {isRoomy && <Text>Who keeps you company?</Text>}
              {names(isRoomy ? seven : everyone)}
              {isRoomy && yours.length > 0 && <Text>Yours</Text>}
              {isRoomy && yours.length > 0 && names(yours)}
              <Text>{hello}</Text>
              <Button key="met" label={`Start with ${name}`} variant="primary" onPress={done} />
              <Text dimColor>{isRoomy ? 'Click a name, or press ctrl+x tab. /mofu draw makes a new one. /mofu hides me.' : 'Click a name, or type it: /mofu nori'}</Text>
            </Box>
          )}
        </Box>
      )
    }

    const { Box, Button, Svg, Text } = $.ui.resolve(e)
    const time = timeOfDay(new Date(await $.clock.now()).getHours())
    const columns = e.props.bodyColumns || 60
    const scale = scaleFor(columns)
    const land = landFor(columns, scale)
    const source = isSlow && !demo ? pictureAt(now, live, world, time, scale, land, await $.clock.now()) : composeScene(demo ? liveScene(now, demo.live, demo.world, time) : liveScene(now, live, world, time), now, scale, land)
    // Wider than the panel on purpose: the chat keeps a drawing inside its box and crops the rest.
    const width = Math.round(land.width * scale)
    const height = Math.round(72 * scale)
    const planet = isPicking ? await (globe ??= readGlobe($)) : null
    let globeNow = ''
    if (planet) {
      await read($, lonAtom)
      const { lon, isTurning } = turnPlanet($, lonOf(planet, now.char.info.id) ?? front ?? 1)
      globeNow = composePlanet(planet, everyone.map(c => c.dweller), now.char.info.id, lon, scale, land, await $.clock.now(), isTurning)
    }
    const names = (list: Entry[]) => (
      <Box flexWrap="wrap" gap="sm">
        {list.map(c => (
          <Button key={`pick-${c.id}`} label={c.name} variant={c.id === now.char.info.id ? 'primary' : 'secondary'} onPress={() => bring($, c.id)} />
        ))}
      </Box>
    )
    const tiles = (list: Entry[]) => planet ? names(list) : (
      <Box flexWrap="wrap" gap="sm">
        {list.map(c => {
          const isChosen = c.id === now.char.info.id
          return (
            <Box key={`face-${c.id}`} flexDirection="column" alignItems="center" gap="sm">
              <Svg source={isChosen ? c.smile : c.face} alt="" width={Math.round(TILE.w * FACE_SCALE)} height={Math.round(TILE.h * FACE_SCALE)} />
              <Button key={`pick-${c.id}`} label={c.name} variant={isChosen ? 'primary' : 'secondary'} onPress={() => bring($, c.id)} />
            </Box>
          )
        })}
      </Box>
    )

    return (
      <Box flexDirection="column" gap="sm">
        {planet ? <Svg source={globeNow} alt={`Mofu: ${name}.`} width={width} height={Math.round(PLANET.h * scale)} /> : <Svg source={source} alt={alt} width={width} height={height} />}
        {isPicking && (
          <Box key="welcome" flexDirection="column" gap="sm">
            <Text>Who keeps you company?</Text>
            {tiles(seven)}
            <Text>{planet ? 'Your moons' : 'Yours'}</Text>
            {yours.length > 0 && tiles(yours)}
            <Text dimColor>{yours.length ? 'Draw another one' : 'Nobody yet. Claude can draw one for you'}: /mofu draw a red fox with a green scarf</Text>
            <Text>{hello} I act out what Claude does.</Text>
            <Box gap="sm" alignItems="center">
              <Button key="met" variant="primary" label={`Start with ${name}`} onPress={done} />
              <Button key="tour" label="Watch the demo" onPress={() => demoGo($, 0)} />
            </Box>
            <Text dimColor>/mofu choose opens this again. /mofu hides me, and calls me back.</Text>
          </Box>
        )}
        {scene && (
          <Box key="story" gap="sm" alignItems="center">
            <Text>{story}</Text>
            <Button key="stop" label="Stop" onPress={() => demoGo($, -1)} />
          </Box>
        )}
      </Box>
    )
  })

  // The small one beside the working word: it does what Claude does in this very second (small.ts).
  // VS Code gives that line too little room, so there it comes only when the side bar has made some for this version.
  on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
    // The line says what Claude does between two tools, also where no small animal is drawn.
    if (e.props.mode !== mode) {
      mode = e.props.mode
      if (isBusy) small($)
      if (isBusy && tools === 0) wonder($, 1500)
    }
    const { isHidden, roomIn } = await read($, prefsAtom)
    if (isHidden || (e.surface !== 'vscode' && e.surface !== 'desktop')) return next(e)
    if (e.surface === 'vscode' && (!roomIn || roomIn !== (await $.session.version()).base)) return next(e)
    const { Box, Svg, Text } = $.ui.resolve(e)
    const now = await castOf($)
    const { act, since, before } = await read($, smallAtom)
    const { parts, sign } = smallParts(now.char.info.helper, act, before)
    const [width, height] = now.char.info.helper.frame
    const source = composeHelper(now, parts, Math.max(0, (await $.clock.now()) - since), sign)
    return (
      <Box gap="sm" alignItems="center">
        <Svg source={source} alt="Mofu" width={width} height={height} />
        <Text>{e.props.message ?? e.props.word}{e.props.suffix}</Text>
      </Box>
    )
  }).catch(($, e, next) => next(e))
}
