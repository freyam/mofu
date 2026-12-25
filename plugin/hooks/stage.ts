// Builds one SVG drawing of the stage (256 x 72 pixel art) from a scene description and the two files.
// Animation is CSS steps(), so every frame and every move lands on whole pixels.
import { picture, pngOf } from './pack'
import type { Actor as Body, Cast, Character, Decor, Light, Pic } from './pack'

export const STAGE = { w: 256, h: 72, line: 56 }
export type Time = 'day' | 'morning' | 'golden' | 'night'
export type Role = 'hero' | 'helper' | 'item'

// One part of what an actor does: a clip for `ms`, on the spot or on the way to `toX`.
// The last part has no end: a loop plays until the drawing rests, a one-time clip stops on its last frame.
// `back` plays the clip from its end to its start, `skip` starts it that many ms in, and `leap` goes to `toX` in an
// arc: how high, and how high over the line it lands. A part without a clip shows nothing.
export type Part = { clip: string; flip?: boolean; toX?: number; ms?: number; rate?: number; back?: boolean; skip?: number; leap?: [number, number] }
export type Player = {
  role: Role
  // The anchor x on the stage, where the first part starts.
  x: number
  parts: readonly Part[]
  // Which of the actor's looks; 0 is the first.
  look?: number
  // How long ago the first part started: a redraw goes on from there.
  elapsed?: number
}
export type Scene = {
  time: Time
  // The shot that plays: some things of the scene only show in one.
  shot: string
  // Things of the character on the ground behind the players.
  things?: { pic: string; x: number }[]
  players: Player[]
  // How long loops play. 0 is a still picture: the last part of every player, where it ends. The chat paints
  // a drawing 30 times a second as long as its source holds any animation, so a still one must hold none.
  playMs: number
}

export const img = (b64: string, x: number, y: number, w: number, h: number) =>
  `<image href="data:image/png;base64,${b64}" x="${x}" y="${y}" width="${w}" height="${h}"/>`

export class Builder {
  css: string[] = []
  defs = new Map<string, string>()
  n = 0
  // `at`: not a drawing that moves, but the one picture of this moment, in ms (motor.ts sends the next one).
  constructor(readonly playMs: number, readonly at?: number) {}

  get isStill() {
    return this.playMs === 0
  }

  private place(dx: number, dy = 0) {
    const id = `a${this.n++}`
    this.css.push(`.${id}{transform:translate(${Math.round(dx)}px,${Math.round(dy)}px)}`)
    return id
  }

  private rule(keyframes: string, timing: string, count: string, delay: number, fill: string) {
    const id = `a${this.n++}`
    this.css.push(`.${id}{animation:${id} ${timing} ${count} ${Math.round(delay)}ms ${fill}}@keyframes ${id}{${keyframes}}`)
    return id
  }

  // Moves a group by dx once, in whole-pixel steps, and leaves it there.
  move(dx: number, ms: number, delay = 0) {
    const steps = Math.abs(Math.round(dx))
    if (!steps) return ''
    if (this.isStill) return this.place(dx)
    return this.rule(`to{transform:translateX(${Math.round(dx)}px)}`, `${Math.max(1, Math.round(ms))}ms steps(${steps})`, '1', delay, 'both')
  }

  // Over an edge in an arc, a picture 12 times a second.
  leap(dx: number, high: number, rise: number, ms: number, delay: number) {
    if (this.isStill) return this.place(dx, -rise)
    const n = Math.max(2, Math.round(ms / 83))
    const frames = Array.from({ length: n + 1 }, (_, i) => {
      const t = i / n
      return `${Math.round(t * 1000) / 10}%{transform:translate(${Math.round(dx * t)}px,${-Math.round(rise * t + 4 * high * t * (1 - t))}px)}`
    })
    return this.rule(frames.join(''), `${Math.round(ms)}ms steps(1)`, '1', delay, 'both')
  }

  // Shows a group from t0 to t1 only (t1 absent: from t0 on).
  during(t0: number, t1?: number) {
    return this.rule('from,to{visibility:visible}', `${Math.max(1, Math.round((t1 ?? t0 + 1) - t0))}ms steps(1)`, '1', t0, t1 === undefined ? 'forwards' : 'none')
  }

  private clip(w: number, h: number) {
    const id = `c${w}x${h}`
    this.defs.set(id, `<clipPath id="${id}"><rect width="${w}" height="${h}"/></clipPath>`)
    return id
  }

  window(body: string, w: number, h: number) {
    return `<g clip-path="url(#${this.clip(w, h)})">${body}</g>`
  }

  // n frames side by side, shown one at a time through a frame-sized window. A loop plays whole rounds
  // for `forMs` and rests on its first frame; a one-time clip stops on its last.
  film(body: string, n: number, w: number, h: number, fps: number, loop: boolean, delay = 0, forMs = this.playMs, isLast = true, isBack = false) {
    if (this.at !== undefined) {
      const i = Math.floor(((this.at - delay) / 1000) * fps + 1e-6)
      return `<g clip-path="url(#${this.clip(w, h)})"><g transform="translate(${-w * (((i % n) + n) % n)},0)">${body}</g></g>`
    }
    let cls = ''
    const round = Math.round((n / fps) * 1000)
    if (this.isStill) {
      if (n > 1 && !loop && !isBack) cls = this.place(-w * (n - 1))
    } else if (n > 1 && loop) {
      cls = this.rule(`to{transform:translateX(${-w * n}px)}`, `${round}ms steps(${n})`, `${Math.max(1, isLast ? Math.floor(forMs / round) : Math.ceil(forMs / round))}`, delay, 'none')
    } else if (n > 1) {
      const lastAt = round - Math.round(1000 / fps)
      const path = isBack ? `from{transform:translateX(${-w * (n - 1)}px)}to{transform:translateX(0)}` : `to{transform:translateX(${-w * (n - 1)}px)}`
      cls = this.rule(path, `${lastAt}ms steps(${n - 1})`, '1', delay, 'both')
    }
    return `<g clip-path="url(#${this.clip(w, h)})"><g class="${cls}">${body}</g></g>`
  }
}

// The parts from `now` on, each in its own group that shows only while it plays.
function perform(b: Builder, body: Body, startX: number, parts: readonly Part[], now: number, line: number, sheet: (c: Body['clips'][string]) => string) {
  const live: { part: Part; x: number; from: number; to?: number }[] = []
  let x = startX
  let t = 0
  parts.forEach((part, i) => {
    const end = t + (part.ms ?? 0)
    if (i === parts.length - 1) live.push({ part, x, from: t - now })
    else if (end > now && !b.isStill) live.push({ part, x, from: t - now, to: end - now })
    x = part.toX ?? x
    t = end
  })
  return live
    .map(({ part, x: at, from, to }) => {
      const clip = body.clips[part.clip]
      if (!clip) return ''
      const [w, h] = clip.frame ?? body.frame
      const [anchorX, anchorY] = clip.anchor ?? body.anchor
      const show = live.length > 1 ? `h${to === undefined ? ' z' : ''} ${b.during(from, to)}` : ''
      const go = part.toX === undefined ? '' : part.leap ? b.leap(part.toX - at, part.leap[0], part.leap[1], part.ms ?? 1000, from) : b.move(part.toX - at, part.ms ?? 1000, from)
      const start = from - (part.skip ?? 0)
      const ax = part.flip ? w - 1 - anchorX : anchorX
      const turn = part.flip ? ` transform="translate(${w},0) scale(-1,1)"` : ''
      const film = b.film(img(sheet(clip), 0, 0, w * clip.frames, h), clip.frames, w, h, clip.fps * (part.rate ?? 1), clip.loop, start, (to ?? b.playMs) - start, to === undefined, part.back)
      return `<g class="${show}"><g transform="translate(${at - ax},${line - anchorY})"><g class="${go}"><g${turn}>${film}</g></g></g></g>`
    })
    .join('')
}

// The same players as one picture of the moment `now` ms after the first part began.
function performAt(b: Builder, body: Body, startX: number, parts: readonly Part[], now: number, line: number, sheet: (c: Body['clips'][string]) => string) {
  let x = startX
  let t = 0
  for (const [k, part] of parts.entries()) {
    const ms = part.ms ?? 0
    if (k < parts.length - 1 && now >= t + ms) {
      x = part.toX ?? x
      t += ms
      continue
    }
    const clip = body.clips[part.clip]
    if (!clip) return ''
    const gone = Math.max(0, now - t)
    const share = part.toX === undefined ? 0 : ms > 0 ? Math.min(1, gone / ms) : 1
    const dx = part.toX === undefined ? 0 : Math.trunc(Math.round(part.toX - x) * share + Math.sign(part.toX - x) * 1e-6)
    const [high, rise] = part.leap ?? [0, 0]
    const dy = part.leap ? -Math.round(rise * share + 4 * high * share * (1 - share)) : 0
    const count = Math.floor(((gone + (part.skip ?? 0)) / 1000) * clip.fps * (part.rate ?? 1) + 1e-6)
    const frame = clip.loop ? count % clip.frames : Math.min(count, clip.frames - 1)
    const i = part.back ? clip.frames - 1 - frame : frame
    const [w, h] = clip.frame ?? body.frame
    const [anchorX, anchorY] = clip.anchor ?? body.anchor
    const ax = part.flip ? w - 1 - anchorX : anchorX
    const turn = part.flip ? ` transform="translate(${w},0) scale(-1,1)"` : ''
    return `<g transform="translate(${x + dx - ax},${line - anchorY + dy})"><g${turn}>${b.window(img(sheet(clip), -i * w, 0, w * clip.frames, h), w, h)}</g></g>`
  }
  return ''
}

// How much land to draw. The stage is 256 wide; the land goes on at both sides of it.
export type Land = { left: number; width: number }

// The panel says its width in text columns. A column is 6 to 10 px, by font. The low end centres the scene and
// the high end sizes the drawing: the chat crops what does not fit, and never stretches a pixel.
export function landFor(columns: number, scale: number): Land {
  const left = Math.max(-16, Math.round(((columns * 6.6) / scale - STAGE.w) / 2))
  // A multiple of 3, so that the width in CSS pixels is whole at every scale: a fraction opens a gap between the pieces of the land.
  return { left, width: 3 * Math.ceil(Math.max(STAGE.w, (columns * 10) / scale) / 3) }
}
// CSS pixels per sprite pixel, from the width of the panel. The art stays sharp only at these three:
// at 150% display scale they are 1, 2 and 3 screen pixels. The middle one is the normal size. A panel too
// narrow for the hero and the items gets the small one, and a very wide one the large one.
export function scaleFor(columns: number): number {
  const px = columns * 7.3
  return px < 340 ? 2 / 3 : px < 1500 ? 4 / 3 : 2
}
const SCENE_ONLY: Land = { left: 0, width: STAGE.w }

export const DOOR = 309

// Fixed places outside the stage, so a wider panel only shows more of the same land.
const spread = (from: number, to: number, step: number) => {
  const all: number[] = []
  for (let k = Math.ceil(from / step); k * step < to; k++) all.push(k)
  return all.map(k => ({ k: Math.abs(k), x: k * step + ((k * k * 13) % 23) }))
}

export function svg(w: number, h: number, scale: number, b: Builder, extraCss: string, body: string, crop = '') {
  const style = [
    'image{image-rendering:pixelated}.h{visibility:hidden}',
    ...b.css,
    extraCss,
    b.isStill || b.at !== undefined ? '' : '@media (prefers-reduced-motion:reduce){*{animation:none!important}.z{visibility:visible}}',
  ].join('')
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}"${crop} width="${Math.round(w * scale)}" height="${Math.round(h * scale)}">` +
    `<style>${style}</style>${once(`<defs>${[...b.defs.values()].join('')}</defs>`, body)}</svg>`
  )
}

// A picture that is used more than once is written once. Nine items walk home with the same drawing.
function once(defs: string, body: string): string {
  const tag = /<image [^>]*\/>/g
  const seen = new Map<string, number>()
  for (const [t] of body.matchAll(tag)) seen.set(t, (seen.get(t) ?? 0) + 1)
  const ids = new Map([...seen].filter(([t, n]) => n > 1 && t.length > 60).map(([t], i) => [t, `p${i}`]))
  if (!ids.size) return defs + body
  const kept = [...ids].map(([t, id]) => t.replace('<image ', `<image id="${id}" `)).join('')
  return defs.replace('</defs>', `${kept}</defs>`) + body.replace(tag, t => (ids.has(t) ? `<use href="#${ids.get(t)}"/>` : t))
}

// `moment`: one picture instead of a drawing that moves: `actors` ms after the scene began, and `land` ms for snow and stars.
export function composeScene(scene: Scene, cast: Cast, scale: number, land = SCENE_ONLY, moment?: { actors: number; land: number }): string {
  const b = moment ? new Builder(0, moment.land) : new Builder(scene.playMs)
  const { char, place } = cast
  const t = scene.time
  const x0 = -land.left
  const x1 = x0 + land.width
  const isOutside = (x: number) => x < -12 || x > STAGE.w + 12
  const pic = (name: string): Pic | undefined => place.info.pics?.[name]
  const show = (p: Pic, x: number, y: number, delay = 0) => {
    const n = p.frames ?? 1
    const strip = picture(place, p, t)
    // Moving things come more than once, like snow, so the drawing holds their picture once.
    if (n > 1) b.defs.set(`f-${p.at}`, `<g id="f-${p.at}">${img(strip, 0, 0, p.w * n, p.h)}</g>`)
    return n > 1
      ? `<g transform="translate(${x - p.ax},${y - p.ay})">${b.film(`<use href="#f-${p.at}"/>`, n, p.w, p.h, p.fps ?? 6, true, delay)}</g>`
      : img(strip, x - p.ax, y - p.ay, p.w, p.h)
  }
  // One picture, used again in many places.
  const stamp = (name: string, x: number, y: number) => {
    const p = pic(name)
    if (!p) return ''
    b.defs.set(`s-${name}`, `<g id="s-${name}">${img(picture(place, p, t), 0, 0, p.w, p.h)}</g>`)
    return `<use href="#s-${name}" x="${x}" y="${y}"/>`
  }
  const layer = (i: number) => {
    const name = place.info.layers[i]
    if (!name) return ''
    let out = ''
    let joints = ''
    for (let k = Math.floor(x0 / STAGE.w); k * STAGE.w < x1; k++) {
      out += stamp(name, k * STAGE.w, 0)
      // On a screen where a pixel of ours is not a whole number of its own, two pieces side by side leave a pale line.
      // The last column of the piece lies under the joint, one pixel wide.
      if (k * STAGE.w > x0) joints += `<svg x="${k * STAGE.w - 0.5}" width="1" height="${STAGE.h}" viewBox="${STAGE.w - 0.75} 0 .5 ${STAGE.h}" preserveAspectRatio="none"><use href="#s-${name}"/></svg>`
    }
    return joints + out
  }
  const isShown = (d: Decor) => (!d.times || d.times.includes(t)) && (!d.shots || d.shots.includes(scene.shot))
  const decor = (on: Decor['on']) =>
    place.info.decor
      .filter(d => d.on === on && isShown(d))
      .map(d => {
        if (d.every === undefined) {
          const p = pic(d.pic)
          return p ? show(p, d.x ?? 0, d.y ?? STAGE.line, d.delay) : ''
        }
        const mix = d.mix ?? [d.pic]
        const [base, times, most] = d.rise ?? [0, 0, 1]
        return spread(x0, x1, d.every)
          .filter(({ x }) => isOutside(x))
          .map(({ k, x }) => {
            const name = mix[k % mix.length] ?? d.pic
            return stamp(name, x, d.rise ? base + ((k * times) % most) : STAGE.line - (pic(name)?.ay ?? 0))
          })
          .join('')
      })
      .join('')

  const things = (scene.things ?? []).map(({ pic: name, x }) => {
    const p = char.info.pics?.[name]
    return p ? img(picture(char, p, t), x - p.ax, STAGE.line - p.ay, p.w, p.h) : ''
  })
  const isOfChar = (p: Player) => p.role === 'hero' || p.role === 'helper'
  const play = (p: Player) => {
    const isChar = isOfChar(p)
    const body = p.role === 'hero' || p.role === 'helper' ? char.info[p.role] : place.info[p.role]
    const looks = body.looks ?? []
    const look = p.look ? looks[(p.look % (looks.length + 1)) - 1] : undefined
    const sheet = (c: Body['clips'][string]) => (isChar ? picture(char, c, t) : picture(place, c, t, look))
    return moment ? performAt(b, body, p.x, p.parts, (p.elapsed ?? 0) + moment.actors, STAGE.line, sheet) : perform(b, body, p.x, p.parts, p.elapsed ?? 0, STAGE.line, sheet)
  }
  // What is home lies in its pen, and the hero is before it: nobody goes through the side of a boat.
  const items = scene.players.filter(p => !isOfChar(p)).map(play)
  const actors = scene.players.filter(isOfChar).map(play)
  const out = [layer(0), decor('sky'), layer(1), decor('ridge'), layer(2), layer(3), decor('ground'), ...things, ...items, decor('home'), ...actors, decor('front'), layer(4)]
  return svg(land.width, STAGE.h, scale, b, '', `<g transform="translate(${land.left},0)">${out.join('')}</g>`, ' preserveAspectRatio="xMinYMid slice"')
}

// The hero on his own, in place, on the editor background: with a rim of light on a dark theme.
export function composeSmall(cast: Pick<Cast, 'char'>, clip: string, playMs: number, scale: number): string {
  const { char } = cast
  const body = char.info.hero
  const [w, h] = body.frame
  const b = new Builder(playMs)
  const strip = (light: Light) => perform(b, body, body.anchor[0], [{ clip }], 0, body.anchor[1], c => picture(char, c, light))
  const css = '.d{display:none}@media (prefers-color-scheme:dark){.l{display:none}.d{display:inline}}'
  return svg(w, h, scale, b, css, `<g class="l">${strip('day')}</g><g class="d">${strip('dark')}</g>`)
}

// The helper beside the working word, on the background of the editor. It shows this very second: thoughts come up beside
// it as three dots, and an answer as short lines. The signs have the colour of the text.
export type Sign = 'dots' | 'lines'
export function composeHelper(cast: Pick<Cast, 'char'>, parts: readonly Part[], elapsed: number, sign?: Sign): string {
  const { char } = cast
  const body = char.info.helper
  const [w, h] = body.frame
  const b = new Builder(30 * 60_000)
  const strip = (light: Light) => perform(b, body, body.anchor[0], parts, elapsed, body.anchor[1], c => picture(char, c, light))
  const css = '.d{display:none}@media (prefers-color-scheme:dark){.l{display:none}.d{display:inline}}'
  const mark = (at: number, d: string) => `<path class="s s${at}" d="${d}" fill="currentColor"/>`
  // Beside the head: a swimmer has it lower.
  const y = body.anchor[1] < h - 8 ? 9 : 4
  const marks = sign === 'dots' ? [0, 1, 2].map(k => mark(k, `M${w - 13 + k * 4} ${y}h3v3h-3z`)) : sign === 'lines' ? [mark(0, `M${w - 7} ${y + 5}h2v-2h2v-2h2v2h-2v2h-2v2h-2z`), mark(1, `M${w - 6} ${y + 10}h6v2h-6z`), mark(2, `M${w - 7} ${y + 15}h2v2h2v2h2v2h-2v-2h-2v-2h-2z`)] : []
  // One after another, and then all of them go.
  const beat = sign ? `.s{opacity:.8}${[0, 1, 2].map(k => `.s${k}{animation:s${k} ${sign === 'dots' ? 1600 : 800}ms steps(1) infinite}@keyframes s${k}{0%{visibility:hidden}${20 + k * 20}%{visibility:visible}85%{visibility:hidden}}`).join('')}` : ''
  return svg(w, h, 1, b, css + beat, `<g class="l">${strip('day')}</g><g class="d">${strip('dark')}</g>${marks.join('')}`)
}

// A face on a small tile, to pick from. The chosen one smiles, on a brighter tile with a frame.
export const TILE = { w: 44, h: 40 }
export function composePortrait(char: Character, isChosen: boolean, scale: number): string | null {
  const f = (isChosen ? (char.faces?.smile ?? char.faces?.happy) : char.faces?.portrait) ?? char.faces?.neutral
  if (!f) return null
  const { w, h } = TILE
  // Corners cut by two pixels, like everything else here.
  const tile = (d: number) => `M${d + 2} ${d}H${w - d - 2}V${d + 1}H${w - d - 1}V${d + 2}H${w - d}V${h - d - 2}H${w - d - 1}V${h - d - 1}H${w - d - 2}V${h - d}H${d + 2}V${h - d - 1}H${d + 1}V${h - d - 2}H${d}V${d + 2}H${d + 1}V${d + 1}H${d + 2}Z`
  const face = img((pngOf(f.w, f.h, f.colours, f.rows) as Uint8Array & { toBase64: () => string }).toBase64(), Math.round((w - f.w) / 2), h - 2 - f.h, f.w, f.h)
  const back = isChosen ? `<path d="${tile(0)}" fill="#f7c02f"/><path d="${tile(2)}" fill="#8fd0f5"/>` : `<path d="${tile(1)}" fill="#6f93b8"/>`
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${Math.round(w * scale)}" height="${Math.round(h * scale)}" shape-rendering="crispEdges"><style>image{image-rendering:pixelated}</style>${back}${face}</svg>`
}
