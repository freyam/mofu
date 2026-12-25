// The hero for the terminal: a face in half blocks, two pixels to a cell.
import type { Character } from './pack'
import type { ShotName } from '../types'

const FACE: Partial<Record<ShotName, string>> = {
  think: 'stare', read: 'stare', search: 'alert', edit: 'squint', run: 'alert', web: 'happy', agent: 'neutral', ask: 'tilt',
  error: 'squint', testsFail: 'tilt', testsPass: 'happy', pushed: 'happy', merged: 'happy', done: 'bark',
  stopped: 'tilt', care: 'happy', fidget: 'blep', prompt: 'happy', hello: 'happy', sleep: 'asleep',
}
export const faceFor = (shot: ShotName): string => FACE[shot] ?? 'neutral'

const NO_COLOUR = 0x01000000 // the terminal's own background
const UPPER = 0x2580
const LOWER = 0x2584

type Pixels = (number | null)[][]

// Half as large, for a window with little room: of each four pixels the colour that is there the most, and the darker one of
// two, so that the eyes stay.
function half(px: Pixels): Pixels {
  const light = (c: number) => ((c >> 16) & 255) * 2 + ((c >> 8) & 255) * 5 + (c & 255)
  return Array.from({ length: Math.ceil(px.length / 2) }, (_, y) => Array.from({ length: Math.ceil((px[0]?.length ?? 0) / 2) }, (_, x) => {
    const four = [px[2 * y]?.[2 * x], px[2 * y]?.[2 * x + 1], px[2 * y + 1]?.[2 * x], px[2 * y + 1]?.[2 * x + 1]].filter(c => c !== null && c !== undefined)
    if (four.length < 2) return null
    const count = (c: number) => four.filter(o => o === c).length
    return [...four].sort((a, b) => count(b) - count(a) || light(a) - light(b))[0] ?? null
  }))
}

// `most`: how many rows there are for it. The face gets smaller for that, and then the neck goes.
// Null for a character without faces, or where not even that has room: the terminal then shows the words alone.
export function faceCells(char: Character, name: string, most = 99): { columns: number; rows: number; cells: Uint32Array } | null {
  const f = char.faces?.[name] ?? char.faces?.neutral
  if (!f || most < 5) return null
  const full: Pixels = Array.from({ length: f.h }, (_, y) => Array.from({ length: f.w }, (_, x) => {
    const ch = f.rows[y]?.[x]
    return ch === undefined || ch === '.' ? null : (f.colours[ch.charCodeAt(0) - 65] ?? null)
  }))
  const px = Math.ceil(f.h / 2) <= most ? full : half(full)
  const columns = px[0]?.length ?? 0
  const rows = Math.min(most, Math.ceil(px.length / 2))
  const cells = new Uint32Array(columns * rows * 3)
  for (let r = 0; r < rows; r++) {
    for (let x = 0; x < columns; x++) {
      const top = px[r * 2]?.[x] ?? null
      const low = px[r * 2 + 1]?.[x] ?? null
      const i = (r * columns + x) * 3
      if (top === null && low === null) cells.set([0x20, NO_COLOUR, NO_COLOUR], i)
      else if (top === null) cells.set([LOWER, low ?? 0, NO_COLOUR], i)
      else cells.set([UPPER, top, low ?? NO_COLOUR], i)
    }
  }
  return { columns, rows, cells }
}
