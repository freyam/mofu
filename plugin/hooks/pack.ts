// Reads character and scene files (docs/characters.md, section 6). A file holds text and pictures, never code.
export type Colours = Record<string, string>
export type Clip = {
  at: number
  size: number
  frames: number
  fps: number
  loop: boolean
  // Pixels of travel in each frame, for a clip that goes somewhere.
  speed?: number
  // How the body is held: stand (left out), sit, crouch, lie. `enter_sit` and `leave_sit` lead in and out.
  pose?: string
  // Frames at which a loop can be left without a jump: there he looks as he does on the first one. Left out: only that one.
  outs?: number[]
  // For a clip with the helper in it: where the helper is on the first frame and on the last, from the hero. It looks
  // at the hero when the clip starts, and away when it ends.
  guest?: [number, number]
  // For an item on its way home: how high over the line it comes to rest.
  rise?: number
  // Its own size and anchor, for a clip with somebody else in it.
  frame?: [number, number]
  anchor?: [number, number]
  // Small things that belong to the clip, like the hole he digs. dx counts from the hero's anchor.
  with?: { pic: string; dx: number }[]
}
// `at`: for a helper, where the first one stands, when the usual place is too close to the hero.
// `looks`: the same clips in other colours, like the paper of the parcels.
export type Actor = { frame: [number, number]; anchor: [number, number]; clips: Record<string, Clip>; looks?: Colours[]; at?: number }
// `fixed`: the same colours at every hour, like the moon.
export type Pic = { at: number; size: number; w: number; h: number; ax: number; ay: number; frames?: number; fps?: number; fixed?: boolean }
export type Face = { w: number; h: number; colours: number[]; rows: string[] }
type Head = { id: string; name: string; by: string; licence: string; colours: Partial<Record<'morning' | 'golden' | 'night' | 'dark', Colours>>; pics?: Record<string, Pic> }

export type Character = Head & {
  // Not finished: only on the stage while somebody draws it, and on no list.
  draft?: boolean
  // What they say about themselves when someone picks them.
  about?: string
  moves: 'walks' | 'swims' | 'flies'
  // What they like to do at rest, more (2) or less (0.5) than others: the names are in body.ts.
  habits?: Partial<Record<string, number>>
  scene: string
  // Where they live when the file of their own world is not there, because a friend sent only the character.
  near?: string
  words: { pass: string; merged: string; compact: string; helper: [string, string] }
  hero: Actor
  helper: Actor
  faces?: Record<string, Face>
}
// Where a thing of the scene stands. `on` is the layer it stands behind or before; without `y` it stands on the line.
export type Decor = {
  pic: string
  // `home` is the near side of where the items go: it covers what is in it, and the hero stands before it.
  on: 'sky' | 'ridge' | 'ground' | 'home' | 'front'
  x?: number
  y?: number
  delay?: number
  times?: string[]
  shots?: string[]
  // Again and again over the land outside the stage, taking turns with `mix`.
  every?: number
  mix?: string[]
  rise?: [number, number, number]
}
export type Place = Head & {
  line: 'ground' | 'water'
  layers: string[]
  decor: Decor[]
  item: Actor
  words: { item: [string, string] }
}
export type Loaded<T> = { info: T; bytes: Uint8Array; from: number }
export type Cast = { char: Loaded<Character>; place: Loaded<Place> }

const LIMIT = 256 * 1024
export const HERO_NEEDS = ['idle', 'go', 'turn', 'look', 'work', 'wait', 'call', 'cheer', 'oops', 'sleep']

const CRC = Uint32Array.from({ length: 256 }, (_, n) => {
  let c = n
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1
  return c >>> 0
})
export function crc32(b: Uint8Array, from = 0, to = b.length): number {
  let c = 0xffffffff
  for (let i = from; i < to; i++) c = (CRC[(c ^ (b[i] ?? 0)) & 255] ?? 0) ^ (c >>> 8)
  return (c ^ 0xffffffff) >>> 0
}
const u32 = (b: Uint8Array, i: number) => (((b[i] ?? 0) << 24) | ((b[i + 1] ?? 0) << 16) | ((b[i + 2] ?? 0) << 8) | (b[i + 3] ?? 0)) >>> 0

export function utf8(b: Uint8Array): string {
  let hex = ''
  for (const x of b) hex += x < 128 && x !== 37 ? String.fromCharCode(x) : `%${x.toString(16).padStart(2, '0')}`
  return decodeURIComponent(hex)
}

const isPng = (b: Uint8Array, at: number) => u32(b, at) === 0x89504e47

// A file may come from anybody, and its numbers and names go into a drawing. So a number is a number, and a name is a word.
const NUMBERS = new Set(['at', 'size', 'w', 'h', 'ax', 'ay', 'frames', 'fps', 'speed', 'rise', 'x', 'y', 'dx', 'delay', 'every', 'frame', 'anchor', 'outs'])
function isSound(value: unknown): boolean {
  if (Array.isArray(value)) return value.every(isSound)
  if (typeof value !== 'object' || value === null) return true
  return Object.entries(value).every(([k, v]) => (NUMBERS.has(k) && v !== null && typeof v !== 'object' ? Number.isFinite(v) : Array.isArray(v) && NUMBERS.has(k) ? v.every(Number.isFinite) : isSound(v)))
}
const isWord = (name: string) => /^[\w-]{1,60}$/.test(name)

// Throws, in words a person can act on, when the file is not what it says.
function open<T extends Head>(bytes: Uint8Array, kind: 1 | 2, actors: (info: T) => [string, Actor, string[]][]): Loaded<T> {
  const no = (why: string): never => {
    throw new Error(why)
  }
  if (bytes.length > LIMIT) no('the file is larger than 256 KB')
  if (utf8(bytes.subarray(0, 4)) !== 'MOFU') no('this is not a Mofu file')
  if (bytes[4] !== kind) no(kind === 1 ? 'this is a scene, not a character' : 'this is a character, not a scene')
  if (bytes[5] !== 1) no('this file needs a newer version of Mofu')
  if (crc32(bytes, 0, bytes.length - 4) !== u32(bytes, bytes.length - 4)) no('the file is damaged')
  const from = 12 + u32(bytes, 8)
  const info = JSON.parse(utf8(bytes.subarray(12, from))) as T
  if (!isSound(info) || !Object.keys(info.pics ?? {}).every(isWord)) no('there is something in the file that does not belong there')
  const check = (name: string, p: { at: number; size: number }) => {
    if (!isPng(bytes, from + p.at) || from + p.at + p.size > bytes.length - 4) no(`the picture "${name}" is missing`)
  }
  for (const [who, actor, needs] of actors(info)) {
    for (const n of needs) if (!actor.clips[n]) no(`${who} has no "${n}"`)
    for (const [n, c] of Object.entries(actor.clips)) check(`${who} ${n}`, c)
  }
  for (const [n, p] of Object.entries(info.pics ?? {})) check(n, p)
  return { info, bytes, from }
}
export const openCharacter = (b: Uint8Array) => open<Character>(b, 1, i => [['hero', i.hero, HERO_NEEDS], ['helper', i.helper, ['go', 'work']]])
export const openPlace = (b: Uint8Array) => open<Place>(b, 2, i => [['item', i.item, ['go', 'stay', 'home']]])

const rgb = (hex: string) => [1, 3, 5].map(i => Number.parseInt(hex.slice(i, i + 2), 16)) as [number, number, number]

// A picture in other light: the same pixels with another colour table.
function recolour(png: Uint8Array, map: Colours): Uint8Array {
  const out = png.slice()
  let i = 8
  while (i < out.length) {
    const n = u32(out, i)
    if (u32(out, i + 4) === 0x504c5445) {
      for (let k = i + 8; k < i + 8 + n; k += 3) {
        const to = map[`#${[0, 1, 2].map(j => (out[k + j] ?? 0).toString(16).padStart(2, '0')).join('')}`]
        if (to) out.set(rgb(to), k)
      }
      const c = crc32(out, i + 4, i + 8 + n)
      out.set([c >>> 24, (c >>> 16) & 255, (c >>> 8) & 255, c & 255], i + 8 + n)
      return out
    }
    i += 12 + n
  }
  return out
}

// A PNG from numbers: each one is a place in the table of colours, and 0 is nothing. The pixels are stored as they are.
export function pngFrom(w: number, h: number, colours: readonly number[], px: Uint8Array): Uint8Array {
  const word = (n: number) => [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255]
  const raw = new Uint8Array((w + 1) * h)
  for (let y = 0; y < h; y++) raw.set(px.subarray(y * w, (y + 1) * w), y * (w + 1) + 1)
  let a = 1
  let b = 0
  for (const x of raw) {
    a = (a + x) % 65521
    b = (b + a) % 65521
  }
  const size = [raw.length & 255, raw.length >> 8]
  const data = new Uint8Array(raw.length + 11)
  data.set([0x78, 1, 1, ...size, ...size.map(v => v ^ 255)])
  data.set(raw, 7)
  data.set(word(((b << 16) | a) >>> 0), raw.length + 7)
  const parts = [Uint8Array.from([0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10])]
  for (const [kind, body] of [['IHDR', [...word(w), ...word(h), 8, 3, 0, 0, 0]], ['PLTE', [0, 0, 0, ...colours.flatMap(c => word(c).slice(1))]], ['tRNS', [0]], ['IDAT', data], ['IEND', []]] as const) {
    const inner = new Uint8Array(body.length + 4)
    inner.set([...kind].map(c => c.charCodeAt(0)))
    inner.set(body, 4)
    parts.push(Uint8Array.from(word(body.length)), inner, Uint8Array.from(word(crc32(inner))))
  }
  const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0))
  let at = 0
  for (const p of parts) {
    out.set(p, at)
    at += p.length
  }
  return out
}
// The same from rows of letters: a colour for each letter, '.' for nothing.
export const pngOf = (w: number, h: number, colours: readonly number[], rows: readonly string[]): Uint8Array =>
  pngFrom(w, h, colours, Uint8Array.from({ length: w * h }, (_, i) => {
    const c = rows[Math.floor(i / w)]?.[i % w] ?? '.'
    return c === '.' ? 0 : c.charCodeAt(0) - 64
  }))

// The colour of a picture as a whole, from its own table: good enough for a moon.
export function colourOf<T extends Head>(file: Loaded<T>, p: { at: number }): string {
  const from = file.from + p.at
  for (let i = from + 8; i < file.bytes.length; i += 12 + u32(file.bytes, i)) {
    if (u32(file.bytes, i + 4) !== 0x504c5445) continue
    const n = u32(file.bytes, i) / 3
    const sum = [0, 0, 0]
    for (let k = 0; k < n * 3; k++) sum[k % 3] = (sum[k % 3] ?? 0) + (file.bytes[i + 8 + k] ?? 0)
    return `rgb(${sum.map(v => Math.round(v / n)).join(',')})`
  }
  return '#8c96c8'
}

const dressed = new Map<Colours, number>()
const drawn = new WeakMap<Uint8Array, Map<string, string>>()
export type Light = 'day' | 'morning' | 'golden' | 'night' | 'dark'

// The picture as text for an SVG, in the light of this hour. Each one is made once.
export function picture<T extends Head>(file: Loaded<T>, p: { at: number; size: number; fixed?: boolean }, light: Light, look?: Colours): string {
  let seen = drawn.get(file.bytes)
  if (!seen) drawn.set(file.bytes, (seen = new Map()))
  const looks = look ? (dressed.get(look) ?? dressed.set(look, dressed.size + 1).get(look)) : 0
  const key = `${p.at} ${light} ${looks}`
  let text = seen.get(key)
  if (text === undefined) {
    const png = file.bytes.subarray(file.from + p.at, file.from + p.at + p.size)
    const hour = light === 'day' || p.fixed ? undefined : file.info.colours[light]
    // First the other paper, then the light of the hour on it.
    const map = look ? { ...hour, ...Object.fromEntries(Object.entries(look).map(([from, to]) => [from, hour?.[to] ?? to])) } : hour
    text = ((map ? recolour(png, map) : png) as Uint8Array & { toBase64: () => string }).toBase64()
    seen.set(key, text)
  }
  return text
}

// What stands in when a character does not have a clip. Every chain ends at one of the ten.
const STAND_IN: Record<string, string> = {
  greet: 'cheer', ready: 'look', celebrate: 'cheer', proud: 'cheer', search: 'look', read: 'look', worry: 'oops',
  care: 'glad', glad: 'idle', watch: 'idle', drink: 'idle', fidget: 'idle', sprint: 'go', fetch: 'go',
}
export function clipName(actor: Actor, wanted: string): string {
  let name = wanted
  while (!actor.clips[name] && STAND_IN[name]) name = STAND_IN[name] ?? 'idle'
  return name
}
