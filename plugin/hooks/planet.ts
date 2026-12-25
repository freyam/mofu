// The planet behind /mofu choose: seven lands on one small ball, and a moon for everybody who was drawn with /mofu draw.
// The side bar has the same planet and can turn it by hand (vscode-panel/media/planet.js). Here it is one drawing: the ground is
// one picture, made for the land that is in front, and everything on it is a flat drawing that leans out at the side. When
// somebody else is picked, the ball turns in a few steps, each of them a new drawing. Pure functions; register.tsx owns the clock.
import { pngFrom } from './pack'
import { Builder, img, svg } from './stage'
import type { Land } from './stage'

export type Globe = {
  lands: string[]
  w: number
  h: number
  colours: number[]
  runs: string
  sheet: string
  size: [number, number]
  at: [number, number, number, number][]
  // lon, lat, which picture, its foot, how large
  things: [number, number, number, number, number, number][]
  clouds: [number, number, number, number][]
}
export type Dweller = {
  id: string
  isOwn: boolean
  isDraft: boolean
  strip: { png: string; frames: number; fps: number; w: number; h: number; ax: number; ay: number }
  head: { png: string; w: number; h: number } | null
  ground: string
}

const R = 130
const FAR = 455
const TILT = (20 * Math.PI) / 180
const STAND = 40
const HERO = 5
const RAD = Math.PI / 180
export const STEP = 360 / 7
export const PLANET = { h: 116, feet: 70 }
const F = FAR - (R * Math.cos(STAND * RAD) * Math.cos(TILT) - R * Math.sin(STAND * RAD) * Math.sin(TILT))
const MIDDLE = PLANET.feet + R * Math.sin(STAND * RAD) * Math.cos(TILT) + R * Math.cos(STAND * RAD) * Math.sin(TILT)
const EDGE = (F * R) / Math.sqrt(FAR * FAR - R * R) // how large the ball is in the drawing

// A place of the ball in the drawing: from its middle, how large things are there, how much they lean, and if it is in front.
function see(lon: number, lat: number, high: number, at: number) {
  const a = (lon - at) * RAD
  const r = R + high
  const x = r * Math.cos(lat * RAD) * Math.sin(a)
  const y0 = r * Math.sin(lat * RAD)
  const z0 = r * Math.cos(lat * RAD) * Math.cos(a)
  const y = y0 * Math.cos(TILT) + z0 * Math.sin(TILT)
  const z = z0 * Math.cos(TILT) - y0 * Math.sin(TILT)
  const s = F / (FAR - z)
  return { x: x * s, y: MIDDLE - y * s, z, s, lean: Math.atan2(x, y + 0.55 * R) / RAD, front: (z * FAR - r * r) / r / Math.hypot(x, y, FAR - z) }
}

// ---- the ground. What each pixel of the ball sees is worked out once; turning it is only another place in the row.
const W = 4 * Math.ceil(EDGE / 2)
const TOP = Math.floor(MIDDLE - EDGE)
const views = new Map<number, { row: Int16Array; place: Int16Array }>()
let ground: { from: Globe; px: Uint8Array } | null = null

function groundOf(globe: Globe): Uint8Array {
  if (ground?.from === globe) return ground.px
  const runs = (Uint8Array as unknown as { fromBase64: (text: string) => Uint8Array }).fromBase64(globe.runs)
  const px = new Uint8Array(globe.w * globe.h)
  for (let i = 0, at = 0; i < runs.length; i += 2) {
    px.fill((runs[i + 1] ?? 0) + 1, at, at + (runs[i] ?? 0))
    at += runs[i] ?? 0
  }
  ground = { from: globe, px }
  return px
}

// `step` 1: the top of the ball, as large as it is drawn. 2: all of it, half as fine, for when it is far away.
function ballAt(globe: Globe, lon: number, step: 1 | 2): string {
  const px = groundOf(globe)
  const w = W / step
  const h = step === 1 ? PLANET.h - TOP : w
  let view = views.get(step)
  if (!view) {
    const row = new Int16Array(w * h).fill(-1)
    const place = new Int16Array(w * h)
    for (let j = 0, i = 0; j < h; j++) {
      for (let c = 0; c < w; c++, i++) {
        const u = ((c + 0.5) * step - W / 2) / F
        const v = (MIDDLE - TOP - (j + 0.5) * step) / F
        const a = u * u + v * v + 1
        const inside = FAR * FAR - a * (FAR * FAR - R * R)
        if (inside <= 0) continue
        const s = (FAR - Math.sqrt(inside)) / a
        const y = (v * s) / R
        const z = (FAR - s) / R
        row[i] = Math.floor((90 - Math.asin(Math.max(-1, Math.min(1, y * Math.cos(TILT) - z * Math.sin(TILT)))) / RAD) * 2)
        place[i] = Math.round((Math.atan2((u * s) / R, z * Math.cos(TILT) + y * Math.sin(TILT)) / RAD) * 2)
      }
    }
    view = { row, place }
    views.set(step, view)
  }
  const { row, place } = view
  const turn = Math.round(lon * 2) + 20 * globe.w
  const out = new Uint8Array(w * h)
  for (let i = 0; i < out.length; i++) {
    const r = row[i] ?? -1
    if (r >= 0 && r < globe.h) out[i] = px[r * globe.w + ((turn + (place[i] ?? 0)) % globe.w)] ?? 0
  }
  return (pngFrom(w, h, globe.colours, out) as Uint8Array & { toBase64: () => string }).toBase64()
}

// ---- turning
export const lonOf = (globe: Globe, id: string): number | null => {
  const i = globe.lands.indexOf(id)
  return i < 0 ? null : i * STEP + 1
}
// The places between two lands, the short way round: slow, fast, slow. The last one is the land itself.
export function wayRound(from: number, to: number): number[] {
  const d = ((((to - from) % 360) + 540) % 360) - 180
  const n = Math.min(9, Math.max(1, Math.round(Math.abs(d) / 11)))
  return Array.from({ length: n }, (_, i) => {
    const t = (i + 1) / n
    return from + d * t * t * (3 - 2 * t)
  })
}

const f = (n: number) => String(Math.round(n * 10) / 10)
const NIGHT = '<rect width="100%" height="100%" fill="#0f1535"/>'

// `now` in ms: whoever moves goes on where they were in the drawing before.
export function composePlanet(globe: Globe, all: readonly Dweller[], chosen: string, lon: number, scale: number, land: Land, now: number, isTurning = false): string {
  const b = new Builder(30 * 60_000)
  const cx = land.left + 128
  const mine = all.find(d => d.isOwn && d.id === chosen)
  const strip = (d: Dweller) => b.film(img(d.strip.png, 0, 0, d.strip.w * d.strip.frames, d.strip.h), d.strip.frames, d.strip.w, d.strip.h, d.strip.fps, true, -(now % ((d.strip.frames / d.strip.fps) * 1000)))
  const stand = (body: string, ax: number, ay: number, x: number, y: number, s: number, lean: number) => `<g transform="translate(${f(x)},${f(y)}) rotate(${f(lean)}) scale(${Math.round(s * 100) / 100}) translate(${-ax},${-ay})">${body}</g>`

  // stars, always the same ones
  let seed = 11
  const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  let stars = ''
  for (let i = 0; i < land.width / 7; i++) stars += `M${Math.floor(dice() * land.width)} ${Math.floor(dice() * PLANET.h * 0.8)}h1v1h-1z`

  const thing = (i: number, [x, y, w, h]: readonly [number, number, number, number]) => {
    b.defs.set('sheet', `<g id="sheet">${img(globe.sheet, 0, 0, globe.size[0], globe.size[1])}</g>`)
    b.defs.set(`t${i}`, `<svg id="t${i}" width="${w}" height="${h}" viewBox="${x} ${y} ${w} ${h}"><use href="#sheet"/></svg>`)
    return `<use href="#t${i}"/>`
  }
  const seen: { z: number; front: number; out: string }[] = []
  for (const [l, lat, i, ax, ay, size] of globe.things) {
    const p = see(l, lat, 0, lon)
    if (p.z < -0.5 * R || p.y > PLANET.h + 8 || Math.abs(p.x) > EDGE + 20) continue
    seen.push({ z: p.z, front: p.front, out: stand(thing(i, globe.at[i] ?? [0, 0, 1, 1]), ax, ay, p.x, p.y, p.s * size, p.lean) })
  }
  let mark = ''
  globe.lands.forEach((id, k) => {
    const d = all.find(o => o.id === id)
    const p = see(k * STEP + HERO, STAND, 0, lon)
    if (!d || p.z < -0.25 * R || p.y > PLANET.h + 10) return
    seen.push({ z: p.z, front: p.front, out: `<ellipse cx="${f(p.x)}" cy="${f(p.y)}" rx="${f(19 * p.s)}" ry="${f(4 * p.s)}" fill="#0a0e28" opacity=".25"/>${stand(strip(d), d.strip.ax, d.strip.ay, p.x, p.y, p.s, p.lean)}` })
    if (id === chosen && !isTurning) mark = cursorOver(b, p.x + Math.sin(p.lean * RAD) * 58, p.y - Math.cos(p.lean * RAD) * 60)
  })
  seen.sort((p, q) => p.z - q.z)
  b.defs.set('air', '<radialGradient id="air"><stop offset=".76" stop-color="#bfe4fa" stop-opacity=".9"/><stop offset=".8" stop-color="#7ec0ec" stop-opacity=".55"/><stop offset="1" stop-color="#4680cd" stop-opacity="0"/></radialGradient>')
  b.defs.set('rim', '<radialGradient id="rim"><stop offset=".86" stop-color="#8fcaf0" stop-opacity="0"/><stop offset="1" stop-color="#8fcaf0" stop-opacity=".6"/></radialGradient>')
  b.defs.set('lit', '<radialGradient id="lit" cx=".34" cy=".16" r=".78"><stop offset=".5" stop-color="#0a1040" stop-opacity="0"/><stop offset="1" stop-color="#0a1040" stop-opacity=".5"/></radialGradient>')
  const round = (fill: string, r = EDGE) => `<circle cy="${f(MIDDLE)}" r="${f(r)}" fill="${fill}"/>`
  const ball = `${round('url(#air)', EDGE * 1.3)}${seen.filter(s => s.front <= 0.02).map(s => s.out).join('')}${round('#3c93d6')}${mine ? img(ballAt(globe, lon, 2), -W / 2, TOP, W, W) : img(ballAt(globe, lon, 1), -W / 2, TOP, W, PLANET.h - TOP)}${round('url(#lit)')}${round('url(#rim)')}${seen.filter(s => s.front > 0.02).map(s => s.out).join('')}${mark}`

  // the moons go round over the planet. Whose turn it is to be near stands large, and the planet goes back.
  const others = all.filter(d => d.isOwn && d !== mine).slice(-6)
  const far = Math.min(150, land.width / 2 - 30)
  const moons = others.map((d, i) => {
    const id = `m${i}`
    const at = (t: number) => {
      const a = (i / others.length + t) * 2 * Math.PI
      return `translate(${f(cx + Math.cos(a) * far)}px,${f(42 + Math.sin(a) * 7)}px)`
    }
    b.css.push(`.${id}{animation:${id} 64s linear infinite -${Math.round(now % 64_000)}ms}@keyframes ${id}{${Array.from({ length: 17 }, (_, k) => `${k * 6.25}%{transform:${at(k / 16)}}`).join('')}}`)
    const head = d.head ? img(d.head.png, 0, 0, d.head.w, d.head.h) : ''
    return `<g class="${id}">${moon(d, 11)}${d.head ? `<g transform="translate(0,-8) scale(.62) translate(${-Math.round(d.head.w / 2)},${-d.head.h})">${head}</g>` : ''}</g>`
  }).join('')
  const near = mine ? `<g transform="translate(${cx},${PLANET.feet + 66})">${moon(mine, 70)}<ellipse cy="-65" rx="19" ry="4" fill="#0a0e28" opacity=".25"/>${stand(strip(mine), mine.strip.ax, mine.strip.ay, 0, -65, 1, 0)}${cursorOver(b, 0, -126)}</g>` : ''
  const place = mine ? `translate(${cx + 98},${f(64 - MIDDLE * 0.3)}) scale(.3)` : `translate(${cx},0)`
  return svg(land.width, PLANET.h, scale, b, '', `${NIGHT}<path d="${stars}" fill="#aab6e0"/>${mine ? '' : moons}<g transform="${place}">${ball}</g>${mine ? moons : ''}${near}`, ' preserveAspectRatio="xMinYMid slice"')
}

function moon(d: Dweller, r: number): string {
  if (d.isDraft) return `<circle r="${r}" fill="none" stroke="#ffd35c" stroke-dasharray="4 3"/>`
  let seed = [...d.id].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 2147483647, 7)
  const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  let spots = ''
  for (let i = 0; i < 12; i++) {
    const a = dice() * 6.283
    const q = Math.sqrt(dice()) * 0.82 * r
    const s = (0.05 + dice() * 0.12) * r
    spots += `<ellipse cx="${f(Math.cos(a) * q)}" cy="${f(Math.sin(a) * q)}" rx="${f(s)}" ry="${f(s * 0.7)}" fill="${i % 2 ? '#fff' : '#0a1040'}" opacity=".18"/>`
  }
  return `<circle r="${r}" fill="${d.ground}"/>${spots}<circle r="${r}" fill="url(#lit)"/><circle r="${r}" fill="url(#rim)"/>`
}

// The cursor of Mofu is over the one who is chosen.
function cursorOver(b: Builder, x: number, y: number): string {
  b.css.push('.up{animation:up 1.2s ease-in-out infinite alternate}@keyframes up{to{transform:translateY(-3px)}}')
  return `<g transform="translate(${Math.round(x)},${Math.round(y)})"><g class="up"><path d="M-3-6h6v13h-6z" fill="#3b3340"/><path d="M-2-5h4v11h-4z" fill="#ffc94a"/></g></g>`
}
