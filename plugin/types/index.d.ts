declare module 'claude-code' {
  interface PluginState {
    mofu: {
      live: Live
      world: World
      prefs: Prefs
      // A long rest: the chat gets a new picture now and then, and has nothing to move (motor.ts).
      isSlow: boolean
      // Counts the changes in the folder of your own characters, so that an open list is drawn again.
      ownAt: number
      // What the small one beside the working word does, since when, and what it did before.
      small: { act: SmallAct; since: number; before: SmallAct | null }
      // The motor has a new picture (motor.ts).
      beat: number
      // The row of faces is open, because /mofu choose asked for it.
      isChoosing: boolean
      // Which land of the planet is in front while the row is open, in degrees. Null: nobody has looked yet.
      lon: number | null
      // The demo while it plays: which step, and its own hero and world.
      demoState: { i: number; live: Live; world: World } | null
    }
  }
}

// `roomIn`: the Claude Code version whose VS Code panel has room for the small animal. The side bar writes it.
export type Prefs = { isHidden: boolean; hasMet: boolean; character: string; roomIn: string }

export type ShotName =
  | 'rest' | 'hello' | 'prompt' | 'think' | 'search' | 'read' | 'edit' | 'run' | 'web' | 'agent' | 'ask' | 'compact'
  | 'error' | 'testsFail' | 'testsPass' | 'pushed' | 'merged' | 'done' | 'stopped' | 'care' | 'fidget' | 'sleep'
  // At rest, one after another (body.ts).
  // What Claude does, and what he does meanwhile (mind.ts).
  | 'write' | 'tell' | 'review' | 'check' | 'test' | 'build' | 'send' | 'wait'
  | 'ponder' | 'muse' | 'pace' | 'peer' | 'antsy' | 'sitout' | 'relief' | 'nudge' | 'welcome'
  | 'gaze' | 'sit' | 'content' | 'stretch' | 'stroll' | 'home' | 'sniff' | 'sip'

export type SmallAct = 'think' | 'tell' | 'write' | 'run' | 'hurry' | 'wait'

// One part of what a character does: a clip for `ms`, on the spot or on the way to `toX`.
// `back` plays it from its end to its start, and `skip` starts it that many ms in.
export type Leg = { clip: string; flip?: boolean; toX?: number; ms?: number; back?: boolean; skip?: number; rate?: number }
// `next`: what follows this time, in place of what always follows.
export type Request = { shot: ShotName; caption: string; next?: ShotName }
export type Live = {
  shot: ShotName
  caption: string
  next?: ShotName
  startX: number
  legs: Leg[]
  startedAt: number
  // Until then only something more important may cut in.
  until: number
  pending: Request | null
}

// `out`: on its way off the stage. `slot` is its place in the row, for as long as it is here.
export type Sheep = { id: string; place: 'field' | 'pen' | 'out'; since: number; slot: number; from?: number }
// A helper and its way: `legs` from `x`, since `since`.
export type Pup = { id: string; slot: number; since: number; x: number; legs: Leg[]; isDone?: boolean; isLeaving?: boolean }
export type World = {
  // Files changed this turn, and whether the work on them is finished (tests passed, or the turn ended).
  files: string[]
  isFilesDone: boolean
  sheep: Sheep[]
  // Subagents that run now, and those who are just leaving.
  pups: Pup[]
  // When the picture last changed for a reason other than the character.
  changedAt: number
}

export type TestResult = { passed: number; failed: number }
