import type { On } from 'claude-code'
import { expect, mock, test } from 'claude-code/testing'

import { crc32 } from '../hooks/pack'
import { PACKS } from './packs'

const BAND = {
  plugin: 'mofu',
  component: 'AbovePrompt',
  requestId: 'mofu',
  props: { hasSurvey: false, isCollapsed: false, isWorking: true, maxRows: 40, bodyColumns: 100, scroll: { offset: 0, bodyRows: 20 }, view: {} },
} as const

const SETTINGS = '/home/me/.claude/mofu/settings.json'

// The world beneath the plugin: files in memory, one tool answer, a clock the test moves.
function engine(on: On, files: Record<string, string> = {}, prefs: Record<string, unknown> = {}) {
  const seen: { answer: Record<string, unknown> } = { answer: { result: {} } }
  const own: Record<string, string> = {} // characters of your own: name -> file
  const clock = mock.clock(on, { now: Date.UTC(2026, 0, 5, 12) })
  mock.store(on, {})
  files[SETTINGS] ??= JSON.stringify({ hasMet: true, ...prefs })
  mock.env(on, { HOME: '/home/me' })
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('command.register', () => ({ value: { command: 'mofu' } }))
  on('session.root', () => ({ value: '/repo' }))
  on('session.id', () => ({ value: 's1' }))
  on('session.version', () => ({ value: { version: '2.1.400', base: '2.1.400' } }))
  on('session.waitUntil', () => ({ value: undefined }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  on('turn.complete', (_, e) => ({ text: e.answer }))
  on('session.state', (_, e) => ({ status: e.status }))
  on('tool.call', () => seen.answer as { result: object })
  const mine = (path: string) => own[/^\/home\/me\/\.claude\/mofu\/characters\/([a-z0-9-]+(?:\.scene)?)(?:\.char)?$/.exec(path)?.[1] ?? ''] ?? ''
  const pack = (path: string) => mine(path) || PACKS[/packs\/([a-z-]+)\.(?:char|scene|json)$/.exec(path)?.[1] ?? '']
  on('fs.exists', (_, e) => ({ value: e.path in files || Boolean(pack(e.path)) || e.path.endsWith('/packs') || (e.path === OWN && Object.keys(own).length > 0) }))
  const file = (id: string, size = 1) => ({ name: id.endsWith('.scene') ? id : `${id}.char`, kind: 'file' as const, size, mtimeMs: 0, isLink: false })
  on('fs.list', (_, e) => ({ value: e.path === OWN ? Object.entries(own).map(([id, b]) => file(id, b.length)) : ['collie', 'golden', 'cat', 'samoyed', 'otter', 'dolphin', 'bird'].map(id => file(id)) }))
  on('fs.read', (_, e) => {
    const own = pack(e.path)
    if (own) return { value: { base64: own } }
    const text = files[e.path]
    if (text === undefined) throw new Error('ENOENT')
    return { value: text }
  })
  on('fs.write', (_, e) => {
    files[e.path] = e.text
    return { value: undefined }
  })
  on('fs.rename', (_, e) => {
    files[e.to] = files[e.from] ?? ''
    delete files[e.from]
    return { value: undefined }
  })
  return { clock, seen, files, own }
}

const START = { cwd: '/repo', surface: 'vscode', isInteractive: true } as const
const END = { durationMs: 65_000, isAborted: false, turnId: 't1', reason: 'answer' } as const

// What the picture says to who cannot see it. The panel itself shows no words at work.
const heard = async (ui: { find: (q: { type: 'Svg' }) => Promise<{ props?: unknown } | undefined> }) => ((await ui.find({ type: 'Svg' }))?.props as { alt?: string } | undefined)?.alt
const toasts = (on: On) => {
  const said: string[] = []
  on('ui.toast', (_, e) => {
    said.push(e.text)
    return { value: undefined }
  })
  return said
}

test('a turn: edit, failing tests, passing tests, failing again. The panel stays quiet', async ($, on) => {
  const { clock, seen } = engine(on)
  const said = toasts(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  const isQuiet = async () => !(await ui.find({ type: 'Text' })) && !(await ui.find({ type: 'Button' }))
  expect(await isQuiet()).toBe(true)

  await $.turn.start({ text: 'fix it', turnId: 't1' })
  expect(await heard(ui)).toBe('Mofu: Moss. On it')
  await clock.advance(20_000)

  seen.answer = { result: { filePath: '/repo/a.ts' } }
  await $.tool.call({ tool: 'Edit', file_path: '/repo/a.ts', old_string: 'a', new_string: 'b' })
  expect(await heard(ui)).toBe('Mofu: Moss. Working on a.ts')
  expect(await isQuiet()).toBe(true)
  await clock.advance(5000)

  seen.answer = { isError: true, result: 'x', text: ' 1 pass\n 1 fail\n(fail) adds' }
  await $.tool.call({ tool: 'Bash', command: 'bun test' })
  expect(await heard(ui)).toBe('Mofu: Moss. 1 of 2 tests failing')
  await clock.advance(20_000)

  seen.answer = { result: { stdout: ' 2 pass\n 0 fail', stderr: '', interrupted: false } }
  await $.tool.call({ tool: 'Bash', command: 'bun test' })
  expect(await heard(ui)).toBe("Mofu: Moss. All 2 tests passed. That'll do.")
  await clock.advance(20_000)
  expect(said).toEqual([])

  seen.answer = { isError: true, result: 'x', text: ' 1 pass\n 1 fail\n(fail) adds' }
  await $.tool.call({ tool: 'Bash', command: 'bun test' })
  expect(await heard(ui)).toBe('Mofu: Moss. 1 of 2 tests failing')
  expect(said).toEqual([])

  await $.turn.complete({ ...END, answer: 'Done.' })
  expect(await isQuiet()).toBe(true)
  await ui.unmount()
})

test('subagents are in what the picture says', async ($, on) => {
  const { clock } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await $.turn.start({ text: 'go', turnId: 't1' })
  await clock.advance(20_000)
  await $.turn.start({ text: 'sub', turnId: 't2', agentId: 'x1' })
  expect(await heard(ui)).toMatch(/1 pup out$/)
  await $.turn.complete({ ...END, turnId: 't2', agentId: 'x1', answer: 'ok' })
  expect(await heard(ui)).toBe('Mofu: Moss. The pup is back')
  await clock.advance(20_000)
  expect(await heard(ui)).toBe('Mofu: Moss. Thinking')
  await ui.unmount()
})

test('the terminal gets his face, or nothing where there is no room', async ($, on) => {
  engine(on)
  await $.session.start({ ...START, surface: 'terminal' })
  const big = await $.ui.mount({ ...BAND, surface: 'terminal' })
  expect((await big.find({ type: 'Raster' }))?.type).toBe('Raster')
  expect(await big.find({ type: 'Text' })).toBe(undefined)
  await big.unmount()
  // Most windows are not that high: there it is half as large, and it always fits.
  for (const maxRows of [7, 10, 17]) {
    const low = await $.ui.mount({ ...BAND, surface: 'terminal', props: { ...BAND.props, maxRows, bodyColumns: 78 } })
    const face = (await low.find({ type: 'Raster' }))?.props as { rows: number; columns: number } | undefined
    expect(face?.rows).toBeLessThanOrEqual(maxRows)
    expect(face?.columns).toBeLessThan(21)
    await low.unmount()
  }
  const small = await $.ui.mount({ ...BAND, surface: 'terminal', props: { ...BAND.props, maxRows: 3 } })
  expect(await small.find({ type: 'Raster' })).toBe(undefined)
  await small.unmount()
})

const moving = async (ui: { drawn: () => Promise<unknown> }) => /animation:/.test(JSON.stringify(await ui.drawn()))

test('he is never frozen: not at work, not while you read, and not in his sleep', async ($, on) => {
  const { clock } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await $.turn.start({ text: 'go', turnId: 't1' })
  // A long thought, without one event.
  for (let s = 0; s < 120; s += 5) {
    expect(await moving(ui)).toBe(true)
    await clock.advance(5000)
  }
  await $.turn.complete({ ...END, answer: 'ok' })
  const drawings = new Set<string>()
  for (let s = 0; s < 200; s += 5) {
    expect(await moving(ui)).toBe(true)
    drawings.add(JSON.stringify(await ui.drawn()))
    await clock.advance(5000)
  }
  expect(drawings.size).toBeGreaterThan(8) // he does this and that
  await clock.advance(150_000)
  // Asleep: nothing for the chat to move, and still another picture when he breathes.
  expect(await moving(ui)).toBe(false)
  const breath = new Set<string>()
  for (let i = 0; i < 12; i++) {
    await clock.advance(500)
    breath.add(JSON.stringify(await ui.drawn()))
  }
  expect(breath.size).toBeGreaterThan(3)
  // And he is up at once.
  await $.turn.start({ text: 'go on', turnId: 't2' })
  expect(await moving(ui)).toBe(true)
  await ui.unmount()
})

test('a reload at rest goes on: he is not frozen, and he falls asleep in the end', async ($, on) => {
  const { clock } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await $.turn.start({ text: 'go', turnId: 't1' })
  await $.turn.complete({ ...END, answer: 'ok' })
  await clock.advance(20_000)
  await $.session.start(START)
  expect(await moving(ui)).toBe(true)
  await clock.advance(400_000)
  expect(await moving(ui)).toBe(false)
  await ui.unmount()
})

test('a session with a mind: each command has its own words, a long wait goes on, and you are called three times', async ($, on) => {
  let open: (() => void) | undefined
  on('tool.call', { tool: 'Bash' }, () => new Promise<{ result: object }>(done => (open = () => done({ result: { stdout: ' 9 pass\n 0 fail', stderr: '', interrupted: false } }))))
  const { clock } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await $.turn.start({ text: 'go', turnId: 't1' })
  await clock.advance(20_000)
  const run = $.tool.call({ tool: 'Bash', command: 'bun test' })
  const looks = new Set<string>()
  for (let s = 0; s < 90; s += 3) {
    await clock.advance(3000)
    looks.add(JSON.stringify(await ui.drawn()))
    expect(await heard(ui)).toBe('Mofu: Moss. Running the tests')
    expect(await moving(ui)).toBe(true)
  }
  expect(looks.size).toBeGreaterThan(5) // a minute and a half, and it is never the same for long
  open?.()
  await run
  expect(await heard(ui)).toBe("Mofu: Moss. All 9 tests passed. That'll do.")
  await $.session.state({ status: 'waiting', waitingFor: 'permission prompt' })
  await clock.advance(3000)
  let last = ''
  let changes = 0
  for (let s = 0; s < 300; s++) {
    await clock.advance(1000)
    const now = JSON.stringify(await ui.drawn())
    expect(now).toMatch(/Waiting for your OK/)
    if (now !== last) changes++
    last = now
  }
  expect(changes).toBe(7) // the wait, and three times a call and the way back. Then he leaves you in peace
  await ui.unmount()
})

const mofu = (args: string) => ({
  command: 'mofu', args, origin: { kind: 'composer' }, presentation: { isFullscreen: false, columns: 100 },
} as const)

test('the welcome: the demo plays to its end, "Got it" closes it for good', async ($, on) => {
  const { clock } = engine(on, {}, { hasMet: false })
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await ui.press({ key: 'tour' })
  expect((await ui.find({ type: 'Text' }))?.text).toMatch(/^1\/6 /)
  await clock.advance(3700)
  expect((await ui.find({ type: 'Text' }))?.text).toMatch(/^2\/6 /)
  await clock.advance(60_000)
  expect((await ui.find({ key: 'met' }))?.type).toBe('Button')
  await ui.press({ key: 'met' })
  expect(await ui.find({ key: 'tour' })).toBe(undefined)
  await ui.unmount()
})

test('the first finished turn ends the welcome too', async ($, on) => {
  engine(on, {}, { hasMet: false })
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await $.turn.start({ text: 'go', turnId: 't1' })
  await $.turn.complete({ ...END, answer: 'ok' })
  expect(await ui.find({ key: 'met' })).toBe(undefined)
  await ui.unmount()
})

test('/mofu hides Moss and calls him back', async ($, on) => {
  engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  expect((await $.command.run(mofu(''))).text).toBe('Moss is out of sight. /mofu undoes that.')
  expect(await ui.find({ type: 'Svg' })).toBe(undefined)
  expect((await $.command.run(mofu(''))).text).toBe('Moss is back.')
  expect((await ui.find({ type: 'Svg' }))?.type).toBe('Svg')
  // A word it does not know changes nothing.
  expect((await $.command.run(mofu('show'))).text).toMatch(/^\/mofu hides.*\/mofu collie/)
  expect((await ui.find({ type: 'Svg' }))?.type).toBe('Svg')
  await ui.unmount()
})

test('/mofu and a name brings another character, and it stays', async ($, on) => {
  const { clock, seen } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  const before = JSON.stringify(await ui.drawn())
  expect((await $.command.run(mofu('golden'))).text).toBe('Biscuit is here.')
  expect(JSON.stringify(await ui.drawn()) === before).toBe(false)
  await clock.advance(20_000)
  expect(await heard(ui)).toBe('Mofu: Biscuit.')
  expect((await $.command.run(mofu('cat'))).text).toBe('Miso is here.')
  await clock.advance(20_000)
  await $.turn.start({ text: 'go', turnId: 't1' })
  await clock.advance(20_000)
  seen.answer = { result: { stdout: ' 2 pass\n 0 fail', stderr: '', interrupted: false } }
  await $.tool.call({ tool: 'Bash', command: 'bun test' })
  expect(await heard(ui)).toBe("Mofu: Miso. All 2 tests passed. Fine. I'm impressed.")
  // The next session starts with the same one.
  await $.session.start(START)
  expect((await $.command.run(mofu(''))).text).toMatch(/^Miso is out of sight/)
  await ui.unmount()
})

test('the first run: seven faces, a pick changes who is on stage, and "Start with" closes it for good', async ($, on) => {
  engine(on, {}, { hasMet: false })
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  const label = async (key: string) => (await ui.find({ key }))?.props
  for (const id of ['collie', 'golden', 'cat', 'samoyed', 'otter', 'dolphin', 'bird']) expect((await ui.find({ key: `pick-${id}` }))?.type).toBe('Button')
  expect(await label('met')).toMatchObject({ label: 'Start with Moss' })
  await ui.press({ key: 'pick-otter' })
  expect(await label('met')).toMatchObject({ label: 'Start with Nori' })
  expect(await label('pick-otter')).toMatchObject({ variant: 'primary' })
  expect(await label('pick-collie')).toMatchObject({ variant: 'secondary' })
  await ui.press({ key: 'met' })
  expect(await ui.find({ key: 'pick-otter' })).toBe(undefined)
  // The next session keeps the choice and does not ask again.
  await $.session.start(START)
  expect(await ui.find({ key: 'met' })).toBe(undefined)
  expect((await $.command.run(mofu(''))).text).toMatch(/^Nori is out of sight/)
  await ui.unmount()
})

test('/mofu choose opens the faces again, and a name works as well as a file name', async ($, on) => {
  engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  expect(await ui.find({ key: 'pick-cat' })).toBe(undefined)
  expect((await $.command.run(mofu('choose'))).text).toMatch(/Moss, Biscuit, Miso, Mochi, Yuzu, Mango, Nori/)
  // The names stand in the order of the lands: what is beside somebody in the list is beside them on the planet.
  const drawn = JSON.stringify(await ui.drawn())
  const lands = (JSON.parse(new TextDecoder().decode((Uint8Array as unknown as { fromBase64: (t: string) => Uint8Array }).fromBase64(PACKS.planet ?? ''))) as { lands: string[] }).lands
  const places = lands.map(id => drawn.indexOf(`pick-${id}`))
  expect(places).toEqual([...places].sort((a, b) => a - b))
  expect((await ui.find({ key: 'pick-cat' }))?.type).toBe('Button')
  // A finished turn does not close it: the person asked for it.
  await $.turn.start({ text: 'go', turnId: 't1' })
  await $.turn.complete({ ...END, answer: 'ok' })
  expect((await ui.find({ key: 'pick-cat' }))?.type).toBe('Button')
  await ui.press({ key: 'met' })
  expect(await ui.find({ key: 'pick-cat' })).toBe(undefined)
  expect((await $.command.run(mofu('Mango'))).text).toBe('Mango is here.')
  await ui.unmount()
})

test('the planet of /mofu choose turns to whoever is picked, and then it stands still', async ($, on) => {
  const { clock } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await $.command.run(mofu('choose'))
  const planet = async () => ((await ui.find({ type: 'Svg' }))?.props as { source?: string } | undefined)?.source ?? ''
  // Without the clock of whoever moves: only the ball and what stands on it.
  const still = async () => (await planet()).replace(/-?\d+ms/g, '')
  const first = await still()
  expect(first).toMatch(/url\(#air\)/)
  await ui.press({ key: 'pick-cat' })
  const seen = new Set<string>()
  for (let i = 0; i < 12; i++) {
    await clock.advance(110)
    seen.add(await still())
  }
  expect(seen.size).toBeGreaterThan(4)
  expect(seen.size).toBeLessThan(11)
  const there = await still()
  await clock.advance(5000)
  expect(await still()).toBe(there)
  await ui.press({ key: 'pick-collie' })
  await clock.advance(3000)
  expect(await still()).toBe(first)
  // Closed: the stage is there again.
  await ui.press({ key: 'met' })
  expect(await planet()).toMatch(/id="s-sky"/)
  await ui.unmount()
})

// A character of your own: a file like any other, in the folder for them.
const OWN = '/home/me/.claude/mofu/characters'
const bytesOf = (text: string) => Uint8Array.from(text, c => c.charCodeAt(0))
function ownFile(name: string, more: Record<string, unknown> = {}) {
  const b = (Uint8Array as unknown as { fromBase64: (t: string) => Uint8Array }).fromBase64(PACKS.cat ?? '')
  const n = new DataView(b.buffer, b.byteOffset).getUint32(8)
  const info = { ...JSON.parse(new TextDecoder().decode(b.slice(12, 12 + n))), id: name.toLowerCase(), name, ...more }
  const text = bytesOf(JSON.stringify(info).replace(/[\u0080-\uffff]/g, c => `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}`))
  const out = new Uint8Array(12 + text.length + b.length - 12 - n)
  out.set(b.slice(0, 8))
  new DataView(out.buffer).setUint32(8, text.length)
  out.set(text, 12)
  out.set(b.slice(12 + n), 12 + text.length)
  new DataView(out.buffer).setUint32(out.length - 4, crc32(out, 0, out.length - 4))
  return (out as Uint8Array & { toBase64: () => string }).toBase64()
}

test('/mofu choose shows your own in a list of their own, and a new one comes while it is open', async ($, on) => {
  const { clock, own } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await $.command.run(mofu('choose'))
  const said = async () => JSON.stringify(await ui.drawn())
  expect(await said()).toMatch(/Nobody yet\. Claude can draw one for you/)
  own.fern = ownFile('Fern')
  own.half = ownFile('Half', { draft: true })
  await clock.advance(1500)
  expect((await ui.find({ key: 'pick-fern' }))?.props).toMatchObject({ label: 'Fern' })
  // Not finished, and not on the stage: nobody can pick it.
  expect(await ui.find({ key: 'pick-half' })).toBe(undefined)
  const text = await said()
  expect(text.indexOf('"Your moons"')).toBeGreaterThan(text.indexOf('pick-otter'))
  expect(text.indexOf('pick-fern')).toBeGreaterThan(text.indexOf('"Your moons"'))
  await ui.press({ key: 'pick-fern' })
  expect(await heard(ui)).toBe('Mofu: Fern.')
  expect((await $.command.run(mofu('choose'))).text).toMatch(/Nori, Fern\. Or let Claude draw/)
  // A new drawing of the one on the stage is there at once.
  own.fern = ownFile('Fern', { name: 'Fernandina' })
  await clock.advance(1500)
  expect(await heard(ui)).toBe('Mofu: Fernandina.')
  await ui.unmount()
})

test('somebody who cannot come is told once, and the one who was here stays, also in the file', async ($, on) => {
  const { clock, own, files } = engine(on, {}, { character: 'fern' })
  const said: string[] = []
  on('ui.toast', (_, e) => {
    said.push(JSON.stringify(e))
    return { value: undefined }
  })
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  await clock.advance(10_000)
  expect(said.length).toBe(1)
  expect(JSON.parse(files[SETTINGS] ?? '{}').character).toBe('collie')
  // A file with something in it that does not belong there is not read.
  own.fern = ownFile('Fern', { hero: { frame: ['80"/><script>', 64], anchor: [40, 61], clips: {} } })
  await $.command.run(mofu('fern'))
  await clock.advance(5000)
  expect(said.length).toBe(2)
  expect(JSON.parse(files[SETTINGS] ?? '{}').character).toBe('collie')
  // Renamed by a friend: the name of the file counts.
  own.tofu = ownFile('Fern')
  await clock.advance(1500)
  await $.command.run(mofu('tofu'))
  await clock.advance(5000)
  expect(said.length).toBe(2)
  expect(JSON.parse(files[SETTINGS] ?? '{}').character).toBe('tofu')
  await ui.unmount()
})

test('a character lives in a world of their own, and in one of ours when the file for it is not there', async ($, on) => {
  const { clock, own } = engine(on)
  await $.session.start(START)
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  const land = async () => ((await ui.find({ type: 'Svg' }))?.props as { source?: string } | undefined)?.source?.match(/id="s-sky"><image href="[^"]+/)?.[0]
  const at = async (name: string) => {
    await $.command.run(mofu(name))
    await clock.advance(20_000)
    return land()
  }
  const [farm, roofs, park] = [await at('moss'), await at('miso'), await at('biscuit')]
  expect(new Set([farm, roofs, park]).size).toBe(3)
  // A friend sent the character alone.
  own.fern = ownFile('Fern', { scene: 'fern', near: 'roofs' })
  await clock.advance(1500)
  expect(await at('fern')).toBe(roofs)
  // And now the world too: it is there at once.
  own['fern.scene'] = PACKS.park ?? ''
  await clock.advance(1500)
  expect(await land()).toBe(park)
  await ui.unmount()
})

test('the small one follows the working line at once, and the tool that runs', async ($, on) => {
  let open: (() => void) | undefined
  on('tool.call', { tool: 'Bash' }, () => new Promise<{ result: object }>(done => (open = () => done({ result: { stdout: '', stderr: '', interrupted: false } }))))
  const { clock } = engine(on)
  await $.session.start(START)
  await $.turn.start({ text: 'go', turnId: 't1' })
  const line = async (mode: string) => {
    const ui = await $.ui.mount({ plugin: 'mofu', component: 'Spinner', requestId: 'main', surface: 'desktop', props: { word: 'Concocting', message: null, suffix: '\u2026', mode } } as never)
    await clock.advance(400)
    const source = ((await ui.find({ type: 'Svg' }))?.props as { source: string }).source
    await ui.unmount()
    return source
  }
  const dots = /animation:s0 1600ms/
  const lines = /animation:s0 800ms/
  expect(dots.test(await line('thinking'))).toBe(true)
  expect(lines.test(await line('responding'))).toBe(true)
  const writes = await line('tool-input')
  expect(dots.test(writes) || lines.test(writes)).toBe(false)
  const call = $.tool.call({ tool: 'Bash', command: 'bun run build' })
  await clock.advance(1000)
  const runs = await line('tool-use')
  expect(dots.test(runs) || lines.test(runs)).toBe(false)
  open?.()
  await call
  expect(dots.test(await line('thinking'))).toBe(true)
})

test('/mofu draw hands the wish to Claude, with the guide, as the words of the person', async ($, on) => {
  const { clock } = engine(on)
  const sent: { text: string; asUser?: boolean }[] = []
  on('prompt.submit', (_, e) => {
    sent.push({ text: e.text, asUser: (e.origin as { asUser?: boolean } | undefined)?.asUser })
    return { text: e.text }
  })
  await $.session.start(START)
  expect((await $.command.run(mofu('draw'))).text).toMatch(/^Say who you want/)
  expect(sent.length).toBe(0)
  expect((await $.command.run(mofu('draw a red Fox with a green scarf'))).text).toMatch(/^Claude draws it now/)
  await clock.advance(100)
  expect(sent.length).toBe(1)
  expect(sent[0]?.text).toMatch(/This is what I want: a red Fox with a green scarf/)
  expect(sent[0]?.text).toMatch(/draw\/GUIDE\.md/)
  expect(sent[0]?.asUser).toBe(true)
})

test('the terminal has the names to pick from in a small window too', async ($, on) => {
  const { files } = engine(on, {}, { hasMet: false })
  await $.session.start({ ...START, surface: 'terminal' })
  const ui = await $.ui.mount({ ...BAND, surface: 'terminal', props: { ...BAND.props, maxRows: 7, bodyColumns: 78 } })
  await ui.press({ key: 'pick-otter' })
  await ui.press({ key: 'met' })
  expect(JSON.parse(files[SETTINGS] ?? '{}')).toMatchObject({ character: 'otter', hasMet: true })
  expect(await ui.find({ key: 'pick-cat' })).toBe(undefined)
  expect((await ui.find({ type: 'Raster' }))?.type).toBe('Raster')
  await ui.unmount()
})

test('the terminal has the names to pick from too', async ($, on) => {
  engine(on, {}, { hasMet: false })
  await $.session.start({ ...START, surface: 'terminal' })
  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  await ui.press({ key: 'pick-bird' })
  expect((await ui.find({ key: 'met' }))?.props).toMatchObject({ label: 'Start with Mango' })
  await ui.press({ key: 'met' })
  expect(await ui.find({ key: 'pick-bird' })).toBe(undefined)
  await ui.unmount()
})

test('a pick in the side bar comes on stage, and a pick here is written for the side bar', async ($, on) => {
  const { clock, files } = engine(on)
  await $.session.start(START)
  files[SETTINGS] = JSON.stringify({ hasMet: true, isHidden: false, character: 'otter', roomIn: '2.1.400' })
  await clock.advance(1100)
  expect((await $.command.run(mofu(''))).text).toMatch(/^Nori is out of sight/)
  expect(JSON.parse(files[SETTINGS] ?? '')).toEqual({ hasMet: true, isHidden: true, character: 'otter', roomIn: '2.1.400' })
  // Half a file, or nonsense, changes nothing.
  files[SETTINGS] = '{"character": "../../x", "isHid'
  await clock.advance(1100)
  files[SETTINGS] = JSON.stringify({ character: '../../x', isHidden: 'yes' })
  await clock.advance(1100)
  expect((await $.command.run(mofu(''))).text).toBe('Nori is back.')
})

test('the small animal beside the working word: in VS Code only where the side bar has made room for this version', async ($, on) => {
  const { clock, files } = engine(on)
  on('ui.render', { component: 'Spinner' }, () => ({ type: 'Text', props: {}, children: ['as always'] }) as never)
  await $.session.start(START)
  const line = { plugin: 'mofu', component: 'Spinner', requestId: 'main', props: { word: 'Concocting', message: null, suffix: '\u2026', mode: 'thinking' } } as const
  const hasAnimal = async (surface: 'vscode' | 'desktop') => {
    const ui = await $.ui.mount({ ...line, surface } as never)
    const has = Boolean(await ui.find({ type: 'Svg' }))
    if (has) expect((await ui.find({ type: 'Text' }))?.text).toBe('Concocting\u2026')
    await ui.unmount()
    return has
  }
  expect(await hasAnimal('vscode')).toBe(false)
  expect(await hasAnimal('desktop')).toBe(true)
  for (const [roomIn, is] of [['2.1.399', false], ['2.1.400', true], ['', false]] as const) {
    files[SETTINGS] = JSON.stringify({ hasMet: true, isHidden: false, character: 'otter', roomIn })
    await clock.advance(1100)
    expect(await hasAnimal('vscode')).toBe(is)
  }
})
