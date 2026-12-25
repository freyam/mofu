import { expect, test } from 'claude-code/testing'

import type { Live, SmallAct, World } from '../types'
import { advance, choreograph, wayOut, request, SHOTS, START, wakeAt } from '../hooks/director'
import { addPup, EMPTY, newTurn, pupDone, sendOff, settle } from '../hooks/flock'
import { isTestCommand, readGit, readTests } from '../hooks/results'
import { HABITS, nextHabit, SLEEP_AT } from '../hooks/body'
import { deedOf, meanwhile, SHOT_OF } from '../hooks/mind'
import type { Deed } from '../hooks/mind'
import { nextLook, smallAct, smallParts } from '../hooks/small'
import { crc32, HERO_NEEDS, openCharacter, openPlace, picture } from '../hooks/pack'
import { DEMO_LENGTH, demoAt, liveScene, meeting } from '../hooks/scenes'
import { composeHelper, composeScene, landFor, scaleFor } from '../hooks/stage'
import { composePlanet, lonOf, wayRound } from '../hooks/planet'
import type { Dweller, Globe } from '../hooks/planet'
import { PACKS } from './packs'

const bytes = (name: string) => (Uint8Array as unknown as { fromBase64: (t: string) => Uint8Array }).fromBase64(PACKS[name] ?? '')
const castOf = (char: string, place: string) => ({ char: openCharacter(bytes(char)), place: openPlace(bytes(place)) })
const cast = castOf('collie', 'farm')
const hero = cast.char.info.hero
// The pairs of the plugin, and one character away from home.
const CASTS = { collie: cast, golden: castOf('golden', 'park'), cat: castOf('cat', 'roofs'), samoyed: castOf('samoyed', 'village'), otter: castOf('otter', 'cove'), dolphin: castOf('dolphin', 'sea'), bird: castOf('bird', 'jungle'), 'cat on the farm': castOf('cat', 'farm') }
const SHOT_NAMES = Object.keys(SHOTS) as (keyof typeof SHOTS)[]

for (const [who, { char }] of Object.entries(CASTS)) {
  const body = char.info.hero
  test(`${who}: every shot and every way to it uses clips that exist`, () => {
    for (const from of ['stand', 'sit', 'crouch', 'lie'] as const) {
      for (const flip of [false, true]) {
        for (const name of SHOT_NAMES) {
          const { legs, end } = choreograph(body, { x: 40, flip, stance: from }, name)
          for (const leg of legs) expect(body.clips[leg.clip] ? leg.clip : `missing ${leg.clip}`).toBe(leg.clip)
          expect(end.flip).toBe(SHOTS[name].flip ?? false)
        }
      }
    }
  })

  test(`${who}: nobody walks while he sits, or sits while he stands`, () => {
    for (const from of ['stand', 'sit', 'crouch', 'lie'] as const) {
      for (const name of SHOT_NAMES) {
        let stance: string = from
        for (const { clip } of choreograph(body, { x: SHOTS[name].x, flip: false, stance: from }, name).legs) {
          const [way, pose] = clip.split('_')
          if (way === 'leave') stance = 'stand'
          else if (way === 'enter') stance = pose ?? ''
          else {
            const pose = body.clips[clip]?.pose ?? 'stand'
            // Moss has no clip for the way out of his crouch: he simply stands.
            if (body.clips[`leave_${stance}`] || stance === 'stand') expect(`${name} ${clip} ${pose}`).toBe(`${name} ${clip} ${stance}`)
            stance = pose
          }
        }
      }
    }
  })
}

test('Moss gets up, turns and trots before he digs', () => {
  const { legs } = choreograph(hero, { x: 200, flip: false, stance: 'sit' }, 'edit')
  expect(legs.map(l => l.clip)).toEqual(['leave_sit', 'turn', 'go', 'turn', 'into_work', 'work'])
})

test('a fast run of tools does not flicker: the shot holds, the last one waits', () => {
  let live: Live = request(hero, START, { shot: 'read', caption: 'a' }, 1000)
  const until = live.until
  live = request(hero, live, { shot: 'search', caption: 'b' }, 1100)
  live = request(hero, live, { shot: 'edit', caption: 'c' }, 1200)
  expect(live.shot).toBe('read')
  expect(live.pending?.shot).toBe('edit')
  expect(wakeAt(live)).toBe(until)
  live = advance(hero, live, until)
  expect(live.shot).toBe('edit')
})

test('news cuts work short, and work does not cut news', () => {
  let live = request(hero, START, { shot: 'run', caption: '' }, 0)
  live = request(hero, live, { shot: 'testsFail', caption: '' }, 10)
  expect(live.shot).toBe('testsFail')
  live = request(hero, live, { shot: 'read', caption: '' }, 20)
  expect(live.shot).toBe('testsFail')
  expect(live.pending?.shot).toBe('read')
})

test('the same work again changes only the words', () => {
  const first = request(hero, START, { shot: 'read', caption: 'Reading a' }, 0)
  const again = request(hero, first, { shot: 'read', caption: 'Reading b' }, 500)
  expect(again).toEqual({ ...first, caption: 'Reading b' })
})

test('a cut comes at a good moment: a step to its end, a loop to a calm frame, a jump to the ground', () => {
  const go = hero.clips.go!
  const legs = [{ clip: 'go', toX: 200, ms: 4000 }, { clip: 'work' }]
  const { leg, from } = wayOut(hero, 0, legs, 1010)
  expect(leg?.clip).toBe('go')
  const stop = (((leg?.skip ?? 0) + (leg?.ms ?? 0)) / 1000) * go.fps
  expect((go.outs ?? [0]).some(o => Math.abs((stop % go.frames) - o) < 0.05 || Math.abs((stop % go.frames) - go.frames - o) < 0.05)).toBe(true)
  expect(from.x).toBeGreaterThanOrEqual(50)
  const jump = wayOut(hero, 0, [{ clip: 'cheer' }], 100)
  expect((jump.leg?.skip ?? 0) + (jump.leg?.ms ?? 0)).toBe(Math.round((hero.clips.cheer!.frames / hero.clips.cheer!.fps) * 1000))
})

test('one sheep per changed file; a new one does not move the others', () => {
  const one = settle({ ...EMPTY, files: ['a.ts'] }, 10)
  const two = settle({ ...one, files: ['a.ts', 'b.ts'] }, 20)
  expect(two.sheep.map(s => [s.id, s.place, s.since])).toEqual([['file:a.ts', 'field', 10], ['file:b.ts', 'field', 20]])
  expect(settle(two, 30)).toBe(two)
})

test('done files go to the pen, and a new turn clears the field', () => {
  const w = settle({ ...EMPTY, files: ['a.ts'] }, 1)
  expect(w.sheep.map(s => s.id)).toEqual(['file:a.ts'])
  expect(settle({ ...w, isFilesDone: true }, 2).sheep[0]?.place).toBe('pen')
  // Unfinished ones leave the stage; what is home stays home.
  expect(newTurn(w, 3).sheep.map(x => x.place)).toEqual(['out'])
  expect(newTurn(settle({ ...w, isFilesDone: true }, 2), 3).sheep.map(x => x.place)).toEqual(['pen'])
  expect(settle(newTurn(w, 3), 60_000).sheep).toEqual([])
})

test('test output of the common runners', () => {
  const cases: [string, number, number][] = [
    [' 9 pass\n 1 fail\n(fail) maths > adds [0.12ms]\nRan 10 tests', 9, 1],
    ['Tests:       1 failed, 9 passed, 10 total\n  ● maths › adds\n', 9, 1],
    [' FAIL  src/a.test.ts > maths > adds\n      Tests  1 failed | 9 passed (10)', 9, 1],
    ['FAILED tests/test_a.py::test_add - assert 1 == 2\n==== 1 failed, 9 passed in 0.12s ====', 9, 1],
    ['48 passed, 2 warnings in 1.20s', 48, 0],
    ['test maths::adds ... FAILED\ntest result: FAILED. 4 passed; 1 failed; 0 ignored\ntest result: ok. 5 passed; 0 failed;', 9, 1],
    ['--- PASS: TestB (0.00s)\n--- FAIL: TestA (0.00s)', 1, 1],
    ['  9 passing (12ms)\n  1 failing\n\n  1) maths adds:', 9, 1],
    ['# pass 9\n# fail 1\nnot ok 3 - adds', 9, 1],
    ['10 examples, 1 failure\nrspec ./spec/a_spec.rb:3 # adds', 9, 1],
  ]
  for (const [text, passed, failed] of cases) expect(readTests(text)).toEqual({ passed, failed })
  expect(readTests('Compiled in 3s. 9 passengers')).toBe(null)
})

test('which commands are tests', () => {
  for (const c of ['bun test', 'npm run test:unit', 'uv run pytest -q', 'cargo test', 'go test ./...', 'npx vitest run', 'pnpm -r test', 'make test']) {
    expect([c, isTestCommand(c)]).toEqual([c, true])
  }
  for (const c of ['ls tests', 'git commit -m "add test"', 'cat test.txt', 'go build']) expect([c, isTestCommand(c)]).toEqual([c, false])
})

test('git news only from a command that does it', () => {
  expect(readGit('git add -A && git commit -m "x" && git push -q')).toBe('pushed')
  expect(readGit('gh pr merge 12 --squash')).toBe('merged')
  expect(readGit('gh pr merge 12 --auto')).toBe(null)
  expect(readGit('echo "git push"')).toBe(null)
  expect(readGit('git push --dry-run')).toBe(null)
})

for (const [who, c] of Object.entries(CASTS)) {
  test(`${who}: every drawing fits, and the same state gives the same drawing`, () => {
    let demo = demoAt(c, null, 0, 1000)
    for (let i = 0; i < DEMO_LENGTH; i++) {
      expect(composeScene(liveScene(c, demo!.live, demo!.world, 'day'), c, 4 / 3, landFor(120, 4 / 3)).length).toBeLessThan(131_072)
      demo = demoAt(c, demo, i + 1, 1000 + (i + 1) * 9000)
    }
    expect(demo).toBe(null)
    const files = Array.from({ length: 9 }, (_, i) => `f${i}`)
    const world: World = ['a', 'b', 'c'].reduce((w, id) => addPup(w, c.char.info.helper, id, 5), settle({ ...EMPTY, files }, 5))
    for (const shot of SHOT_NAMES) {
      const live = request(c.char.info.hero, START, { shot, caption: '' }, 10)
      for (const time of ['day', 'night'] as const) {
        const svg = composeScene(liveScene(c, live, world, time), c, 4 / 3, landFor(120, 4 / 3))
        expect(svg.length).toBeLessThan(131_072)
        expect(svg).toBe(composeScene(liveScene(c, live, world, time), c, 4 / 3, landFor(120, 4 / 3)))
        const still = composeScene(liveScene(c, live, world, time), c, 4 / 3, undefined, { actors: 90_000, land: 0 })
        expect(/animat|keyframes/.test(still)).toBe(false)
        // Picture data may spell anything, so only the drawing around it counts.
        expect(/undefined|NaN/.test(svg.replace(/base64,[^"]+/g, ''))).toBe(false)
      }
    }
  })
}

test('the hero is before the pen, and what is home is in it', () => {
  for (const [who, c] of Object.entries(CASTS)) {
    const pen = c.place.info.decor.find(d => d.on === 'home')
    expect(pen ? who : `${who} has no pen`).toBe(who)
    const world = addPup(settle({ ...EMPTY, files: ['a'] }, 5), c.char.info.helper, 'p', 5)
    // Only the order counts here, so every picture is one letter: the item, the near side of the pen, the helper, the hero.
    const scene = { ...liveScene(c, request(c.char.info.hero, START, { shot: 'read', caption: '' }, 10), world, 'day'), playMs: 0 }
    const item = scene.players.filter(p => p.role === 'item')
    const near = { ...c, place: { ...c.place, info: { ...c.place.info, decor: pen ? [pen] : [] } } }
    const draw = (players: typeof scene.players) => composeScene({ ...scene, things: [], players }, near, 1)
    const data = (svg: string) => [...svg.matchAll(/base64,([^"]+)/g)].map(m => m[1] ?? '')
    const land = data(draw([]))
    const own = (role: (p: (typeof item)[number]) => boolean) => data(draw(scene.players.filter(role))).find(d => !land.includes(d)) ?? 'nothing'
    const penData = picture(c.place, c.place.info.pics?.[pen?.pic ?? ''] ?? { at: 0, size: 0 }, 'day')
    const all = data(draw(scene.players))
    const at = [own(p => p.role === 'item'), penData, own(p => p.role === 'helper'), own(p => p.role === 'hero')].map(d => all.indexOf(d))
    expect(at.includes(-1) ? `${who}: ${at}` : who).toBe(who)
    expect([...at].sort((x, y) => x - y)).toEqual(at)
  }
})

test('the meadow fills the widest panel, and stays inside the size limit', () => {
  const world = ['a', 'b', 'c'].reduce((w, id) => addPup(w, cast.char.info.helper, id, 1), settle({ ...EMPTY, files: ['a', 'b', 'c', 'd', 'e'] }, 1))
  for (const columns of [20, 46, 47, 120, 205, 206, 400]) {
    const scale = scaleFor(columns)
    const land = landFor(columns, scale)
    expect(land.width * scale).toBeGreaterThanOrEqual(columns * 10)
    // A width with a fraction shows a line where the land repeats.
    expect(Math.abs(land.width * scale - Math.round(land.width * scale))).toBeLessThan(1e-6)
    const svg = composeScene(liveScene(cast, request(hero, START, { shot: 'web', caption: '' }, 10), world, 'night'), cast, scale, land)
    expect(svg.length).toBeLessThan(110_000)
  }
  // The normal size for a normal panel; it only steps down when there is no room, and up when there is plenty.
  expect([30, 60, 120, 200, 260].map(scaleFor)).toEqual([2 / 3, 4 / 3, 4 / 3, 4 / 3, 2])
})

test('no work shot shows Moss from behind', () => {
  for (const name of Object.keys(SHOTS) as (keyof typeof SHOTS)[]) {
    for (const leg of choreograph(hero, { x: 40, flip: true, stance: 'sit' }, name).legs) expect(leg.clip).not.toMatch(/back|front/)
  }
})

test('a file that is not right is refused, with a reason', () => {
  const good = bytes('collie')
  const no = (b: Uint8Array) => {
    try {
      openCharacter(b)
      return 'opened'
    } catch (e) {
      return (e as Error).message
    }
  }
  expect(no(good)).toBe('opened')
  expect(no(bytes('farm'))).toBe('this is a scene, not a character')
  expect(no(good.slice(0, 5000))).toBe('the file is damaged')
  const bent = good.slice()
  bent[40000] = (bent[40000] ?? 0) ^ 1
  expect(no(bent)).toBe('the file is damaged')
  expect(no(new Uint8Array(300_000))).toBe('the file is larger than 256 KB')
  expect(crc32(Uint8Array.from([49, 50, 51]))).toBe(0x884863d2)
})

test('night is the same picture with another colour table', () => {
  const clip = hero.clips.idle!
  const day = picture(cast.char, clip, 'day')
  const night = picture(cast.char, clip, 'night')
  expect(night.length).toBe(day.length)
  expect(night === day).toBe(false)
})

test('a character with only the ten clips can play every shot', () => {
  const few = { ...hero, clips: Object.fromEntries(HERO_NEEDS.map(n => [n, hero.clips[n]!])) }
  for (const shot of Object.keys(SHOTS) as (keyof typeof SHOTS)[]) {
    for (const leg of choreograph(few, { x: 30, flip: true, stance: 'lie' }, shot).legs) expect(HERO_NEEDS).toContain(leg.clip)
  }
})

test('a second helper does not make the first one come again, and nobody just disappears', () => {
  const body = hero.clips.idle ? cast.char.info.helper : cast.char.info.helper
  const one = addPup(EMPTY, body, 'a', 0)
  const two = addPup(one, body, 'b', 5000)
  expect(two.pups[0]).toEqual(one.pups[0])
  expect(two.pups[0]!.slot === two.pups[1]!.slot).toBe(false)
  const away = sendOff(pupDone(two, 'a'), body, 9000, null)
  expect(away.pups[0]!.legs.at(-1)).toMatchObject({ clip: 'go', toX: 309 })
  expect(away.pups[1]).toEqual(two.pups[1])
})

for (const [who, c] of Object.entries(CASTS)) {
  test(`${who}: the helper stands where the hero's own picture shows it, before and after`, () => {
    const live = request(c.char.info.hero, START, { shot: 'care', caption: '' }, 0)
    const meet = meeting(c, live)
    if (!meet) return
    const body = c.char.info.helper
    const w = sendOff(pupDone(addPup(EMPTY, body, 'a', -20_000), 'a'), body, 0, meet)
    let x = w.pups[0]!.x
    let t = 0
    for (const leg of w.pups[0]!.legs) {
      if (leg.clip === '') expect(Math.abs(x - meet.x)).toBeLessThanOrEqual(1)
      if (leg.clip === '') expect(Math.abs(t - meet.from)).toBeLessThanOrEqual(1)
      x = leg.toX ?? x
      t += leg.ms ?? 0
    }
  })
}

for (const [who, { char }] of Object.entries(CASTS)) {
  test(`${who}: the habits change, none comes back soon, and after four minutes comes the sleep`, () => {
    let seed = 7
    const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647
    const all = new Set<string>()
    for (let night = 0; night < 40; night++) {
      let at = 0
      let recent: string[] = []
      for (;;) {
        const { shot, inMs } = nextHabit(char.info, at, recent, dice)
        at += inMs
        if (shot === 'sleep') break
        expect(recent.slice(-2)).not.toContain(shot)
        expect(char.info.hero.clips[HABITS[shot]] ? shot : `no clip for ${shot}`).toBe(shot)
        if (at < 45_000) expect(['gaze', 'sit', 'content', 'stretch']).toContain(shot) // you read now: he stays where he is
        recent = [...recent, shot].slice(-3)
        all.add(shot)
        at += SHOTS[shot].minMs
      }
      expect(at).toBeGreaterThan(SLEEP_AT - 1)
      expect(at).toBeLessThan(SLEEP_AT + 8000)
    }
    expect(all.size).toBeGreaterThan(5)
  })
}

test('nobody holds the last picture of a move that plays once', () => {
  const few = { ...hero, clips: Object.fromEntries(HERO_NEEDS.map(n => [n, hero.clips[n]!])) }
  for (const [who, body] of [...Object.entries(CASTS).map(([n, c]) => [n, c.char.info.hero] as const), ['only ten clips', few] as const]) {
    for (const shot of SHOT_NAMES) {
      const live = request(body, { ...START, until: 0 }, { shot, caption: '' }, 60_000)
      const last = live.legs.at(-1)!
      const clip = body.clips[last.clip]!
      if (clip.loop) continue
      const before = live.legs.slice(0, -1).reduce((sum, l) => sum + (l.ms ?? 0), 0)
      const still = live.until - live.startedAt - before - (clip.frames / clip.fps) * 1000
      expect([who, shot, still <= 300 && wakeAt(live) !== null]).toEqual([who, shot, true])
    }
  }
})

test('somebody with only the ten clips has habits too', () => {
  const clips = Object.fromEntries(Object.entries(hero.clips).filter(([n]) => HERO_NEEDS.includes(n)))
  const seen = new Set(Array.from({ length: 30 }, (_, i) => nextHabit({ id: 'fern', moves: 'walks', hero: { ...hero, clips } }, 60_000, [], () => (i % 10) / 10).shot))
  expect(seen.size).toBeGreaterThan(1)
})

test('what a shell command is for', () => {
  const is: [Deed, string[]][] = [
    ['test', ['bun test', 'cd app && npm test -- --watch=false', 'uv run pytest -q 2>&1 | tail -5', 'timeout 60 cargo test']],
    ['build', ['npm install', 'cd web && pnpm build', 'docker compose up -d', 'make', 'uv sync && echo done']],
    ['check', ['npx tsc --noEmit', 'ruff check .', 'uv run mypy src', 'pre-commit run --all-files']],
    ['send', ['git push origin main', 'git add -A && git commit -m "run the tests"', 'gh pr create --fill']],
    ['review', ['git status', 'git diff --stat | tail -3', 'gh pr view 12', 'docker logs web']],
    ['search', ['grep -rn "npm test" src', 'cd src && ls -la', 'rg foo | head', 'find . -name "*.ts"']],
    ['read', ['cat a.txt', 'sed -n 1,80p b.ts', 'head -5 x; wc -l y']],
    ['edit', ['sed -i s/a/b/ x', 'cat > a.txt <<\'E\'\ngit push\nE', 'mkdir -p a && cp b a/']],
    ['wait', ['sleep 30', 'until curl -s localhost; do sleep 1; done']],
    ['web', ['curl -s https://example.com | jq .a']],
    ['run', ['python3 script.py', 'node x.mjs', 'python3 - <<E\nprint("npm test")\nE', '']],
  ]
  for (const [deed, commands] of is) for (const c of commands) expect(`${c}: ${deedOf(c)}`).toBe(`${c}: ${deed}`)
})

test('a long wait has a story, and each thing in it can be played', () => {
  let seed = 5
  const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  for (const deed of Object.keys(SHOT_OF) as Deed[]) {
    expect(SHOTS[SHOT_OF[deed]] ? deed : `no shot for ${deed}`).toBe(deed)
    const seen = new Set<string>()
    let recent: string[] = []
    for (let at = 0; at < 600_000; ) {
      const { shot, inMs } = meanwhile(deed, at, recent, dice)
      expect(SHOTS[shot] ? shot : `no shot ${shot}`).toBe(shot)
      expect(shot).not.toBe(recent.at(-1))
      recent = [...recent, shot].slice(-3)
      seen.add(shot)
      at += inMs + SHOTS[shot].minMs
    }
    expect(seen.size).toBeGreaterThan(4)
  }
})

test('forty helpers: three stay, the others run past, and all of them are gone in the end', () => {
  const { helper } = cast.char.info
  let world = EMPTY
  for (let i = 0; i < 40; i++) world = addPup(world, helper, `h${i}`, 1000 + i * 50)
  expect(world.pups.length).toBe(40)
  expect(world.pups.filter(p => p.slot >= 0).length).toBe(3)
  expect(world.pups.filter(p => p.slot < 0 && p.legs[0]?.clip).length).toBe(6)
  expect(composeScene(liveScene(cast, START, world, 'day'), cast, 4 / 3, landFor(180, 4 / 3)).length).toBeLessThan(131_072)
  for (let i = 0; i < 40; i++) world = pupDone(world, `h${i}`)
  world = sendOff(world, helper, 60_000, null)
  expect(world.pups.every(p => p.isLeaving)).toBe(true)
  expect(sendOff(world, helper, 200_000, null).pups.length).toBe(0)
})

const ACTS: SmallAct[] = ['think', 'tell', 'write', 'run', 'hurry', 'wait']
test('the small one: every act of everybody can be drawn, always moves, and is light', () => {
  for (const [who, c] of Object.entries(CASTS)) {
    for (const act of ACTS) {
      for (const before of [null, ...ACTS]) {
        const { parts, sign } = smallParts(c.char.info.helper, act, before)
        for (const p of parts) expect(c.char.info.helper.clips[p.clip] ? who : `${who} has no ${p.clip}`).toBe(who)
        for (const elapsed of [0, 700, 90_000]) {
          const svg = composeHelper(c, parts, elapsed, sign)
          expect(svg.length).toBeLessThan(20_000)
          expect(/animation:/.test(svg)).toBe(true)
          expect(/undefined|NaN/.test(svg.replace(/base64,[^"]+/g, ''))).toBe(false)
        }
      }
    }
  }
})

test('the small one says this very second: a thought, an answer, a tool, and a tool that takes long', () => {
  expect(smallAct('requesting', false, 0)).toBe('think')
  expect(smallAct('thinking', false, 0)).toBe('think')
  expect(smallAct('responding', false, 0)).toBe('tell')
  expect(smallAct('tool-input', false, 0)).toBe('write')
  expect(smallAct('tool-use', true, 3000)).toBe('hurry')
  const long: SmallAct[] = []
  for (let ms = 0; ms < 60_000; ms += nextLook(ms)) long.push(smallAct('tool-use', true, ms))
  expect(long).toEqual(['hurry', 'wait', 'run', 'wait', 'run', 'wait', 'run'])
})

test('the planet: every land and every moon can be drawn, at every width, and is light', () => {
  const globe = JSON.parse(new TextDecoder().decode(bytes('planet'))) as Globe
  const dweller = (id: string, isOwn: boolean, isDraft = false): Dweller => {
    const { char } = castOf(isOwn ? 'cat' : id, 'farm')
    const c = char.info.hero.clips.idle!
    const [w, h] = c.frame ?? char.info.hero.frame
    return { id, isOwn, isDraft, strip: { png: picture(char, c, 'day'), frames: c.frames, fps: c.fps, w, h, ax: 40, ay: 61 }, head: null, ground: '#7a9a50' }
  }
  const seven = globe.lands.map(id => dweller(id, false))
  const own = Array.from({ length: 9 }, (_, i) => dweller(`moon-${i}`, true, i === 8))
  for (const all of [seven, [...seven, ...own]]) {
    for (const { id } of all) {
      for (const columns of [30, 74, 260]) {
        const scale = scaleFor(columns)
        const svg = composePlanet(globe, all, id, lonOf(globe, id) ?? 77, scale, landFor(columns, scale), 1234)
        expect(svg.length).toBeLessThan(110_000)
        expect(/NaN|undefined/.test(svg.replace(/base64,[^"]+/g, ''))).toBe(false)
      }
    }
  }
})

test('the planet turns the short way round, and ends exactly there', () => {
  for (const [from, to] of [[1, 258], [300, 10], [10, 10.5], [0, 179]] as const) {
    const way = wayRound(from, to)
    expect(way.length).toBeLessThanOrEqual(9)
    expect(Math.round((((((way.at(-1) ?? 0) - to) % 360) + 360) % 360) * 1000) % 360_000).toBe(0)
    expect(Math.abs((way.at(-1) ?? 0) - from)).toBeLessThanOrEqual(180)
  }
})
