// What Claude is doing, and what somebody who keeps it company does meanwhile. Four of five tool calls are shell commands,
// so this reads what a command is for. And most of the time goes by in a few long waits, so a wait has a story: first he
// looks closely, then he cannot keep still, then he sits down for longer. Pure functions; register.tsx owns the clock.
import type { ShotName } from '../types'
import { isTestCommand } from './results'

export type Deed = 'think' | 'write' | 'tell' | 'read' | 'search' | 'edit' | 'review' | 'check' | 'test' | 'build' | 'send' | 'wait' | 'run' | 'web' | 'agent' | 'ask'

// What he does as soon as it begins.
export const SHOT_OF: Record<Deed, ShotName> = {
  think: 'think', write: 'write', tell: 'tell', read: 'read', search: 'search', edit: 'edit', review: 'review', check: 'check',
  test: 'test', build: 'build', send: 'send', wait: 'wait', run: 'run', web: 'web', agent: 'agent', ask: 'ask',
}

// A line of the shell, without what is in quotes and in here-documents: those are words for other programs.
const bare = (command: string) =>
  command.replace(/<<-?\s*['"]?(\w+)['"]?[^\n]*\n[\s\S]*?^\s*\1\s*$/gm, '<<').replace(/"(?:\\.|[^"\\])*"|'[^']*'/g, '""').replace(/(^|\s)#[^\n]*/g, '$1')

const PM = '(?:npm|pnpm|yarn|bun|deno)(?: run)?(?: -[-\\w=]+)*'
const KINDS: [Deed, RegExp][] = [
  ['build', new RegExp(`^(?:${PM} (?:i|install|ci|add|build|bundle)\\b|make\\b|cmake\\b|ninja\\b|docker(?: compose(?: -\\S+ \\S+)*)? (?:build|pull|up)\\b|cargo (?:build|install|run)\\b|go (?:build|install|get|mod)\\b|uv (?:sync|pip|add|build|lock)\\b|pip3? install\\b|poetry (?:install|add|build)\\b|brew install\\b|apt(?:-get)? \\b|(?:\\./)?gradlew?\\b|mvn\\b|xcodebuild\\b|dotnet (?:build|restore|publish)\\b|vite build\\b|next build\\b|webpack\\b|tsup\\b|turbo\\b|terraform (?:init|plan)\\b|tar\\b|unzip\\b|ffmpeg\\b)`)],
  ['send', /^(?:git (?:-C \S+ )?(?:push|commit|merge|rebase|tag|cherry-pick)\b|gh (?:pr (?:create|merge|comment|review|edit)|release create|repo create)\b|(?:npm|cargo|twine|vsce) (?:publish|upload)\b|kubectl apply\b|terraform apply\b|vercel\b|fly(?:ctl)? deploy\b)/],
  ['check', new RegExp(`^(?:(?:npx|bunx|uvx|uv run|${PM}) )?(?:tsc|eslint|ruff|mypy|pyright|biome|prettier|black|flake8|clippy|shellcheck|pre-commit|audit|golangci-lint|lint|typecheck|type-check|format)\\b|^(?:cargo (?:check|clippy|fmt)|go (?:vet|fmt)|claude plugin validate)\\b`)],
  ['wait', /^(?:sleep|wait|until|while|watch|tail (?:-\w*f|--follow)|gh run watch|kubectl (?:wait|rollout)|(?:docker )?logs -f)\b/],
  ['web', /^(?:curl|wget|http|httpie|ssh|scp|rsync|aws|gcloud|az|kubectl|psql|mysql|redis-cli|dig|ping)\b/],
  ['edit', /^(?:sed -\w*i|perl -\w*i|tee|patch|git (?:-C \S+ )?(?:add|apply|checkout|switch|restore|reset|mv|rm|stash|worktree|clean|config)|mv|cp|rm|mkdir|touch|chmod|ln|truncate)\b/],
  ['review', /^(?:git (?:-C \S+ )?(?:log|diff|status|show|blame|branch|reflog|fetch|pull|remote|rev-parse|rev-list|ls-files|ls-tree|ls-remote|check-ignore|merge-base|archive|describe)|gh|docker(?: compose(?: -\S+ \S+)*)? (?:ps|logs|images|inspect|stats|volume|network)|terraform (?:show|output|state))\b/],
  ['search', /^(?:grep|egrep|rg|ugrep|ag|find|fd|ls|tree|which|locate|git (?:-C \S+ )?grep)\b/],
  ['read', /^(?:cat|bat|less|more|head|tail|sed|awk|wc|jq|yq|diff|cmp|stat|file|du|df|ps|env|echo|printf|date|pwd|sort|uniq|cut|column|xxd|strings|tr|seq|base64|pgrep|free|ss|uptime|id|nproc|dirname|basename|readlink|realpath|paste|ffprobe|lsof|top|uname|whoami|md5sum|sha256sum|tac|column|hexdump|open)\b/],
]
const WEIGHT: Deed[] = ['test', 'build', 'send', 'check', 'wait', 'web', 'run', 'edit', 'review', 'search', 'read']

// What a command is for. A line of many commands is for the heaviest thing in it: nobody runs the tests by the way.
export function deedOf(command: string): Deed {
  const line = bare(command)
  if (isTestCommand(line)) return 'test'
  const found = new Set<Deed>()
  for (const part of line.split(/&&|\|\||;|\n|\||\$\(|`|&(?!\d|>)/)) {
    // What only sets the scene: a folder, a variable, a time limit, a bracket.
    let p = part.trim().replace(/^[({!\s]+/, '')
    for (let before = ''; before !== p; ) {
      before = p
      p = p.replace(/^(?:\w+=\S*\s+|(?:sudo|time|nohup|exec|command|then|do|else|if|xargs|env)\s+(?:-\S+\s+)*|timeout\s+(?:-\S+\s+)*\S+\s+)/, '')
    }
    if (!p || /^(?:cd|export|set|source|\.|fi|done|esac|for|case|true|false|exit|return|break|continue|do|umask|kill|pkill|setsid|disown|trap|local|shift|read|\w+=\S*$)(?:\s|$)/.test(p)) continue
    if (/(?:^|[^>&\d])>{1,2}\s*(?!\/dev\/null|&)\S/.test(p) && /^(?:cat|echo|printf)\b/.test(p)) found.add('edit')
    else found.add(KINDS.find(([, re]) => re.test(p))?.[0] ?? 'run')
  }
  const deed = WEIGHT.find(d => found.has(d)) ?? 'run'
  // A small script that writes into a file is work on that file.
  return deed === 'run' && /\bopen\([^)\n]*,\s*['"][wa]b?['"]|write_text\(|writeFile|Bun\.write\(/.test(command) ? 'edit' : deed
}

// ---- a long wait

type Pool = Partial<Record<ShotName, number>>
type Stage = { from: number; pause: [number, number]; does: Pool }
const INSIDE: Stage[] = [ // Claude thinks: he thinks too
  { from: 0, pause: [6500, 9500], does: { ponder: 3, muse: 2 } },
  { from: 25_000, pause: [8000, 13_000], does: { pace: 3, ponder: 3, muse: 2, gaze: 1 } },
  { from: 70_000, pause: [9000, 16_000], does: { pace: 3, ponder: 3, muse: 2, sip: 2, home: 1, gaze: 2 } },
]
const OUTSIDE: Stage[] = [ // something runs out there: he waits for it to come back
  { from: 0, pause: [7000, 10_000], does: { peer: 3, antsy: 2 } },
  { from: 25_000, pause: [8000, 13_000], does: { pace: 3, antsy: 2, peer: 2, sitout: 2 } },
  { from: 70_000, pause: [10_000, 18_000], does: { sitout: 3, pace: 2, sip: 2, antsy: 2, peer: 2, muse: 1 } },
]
const IS_INSIDE = new Set<Deed>(['think', 'write', 'tell'])

export function meanwhile(deed: Deed, ms: number, recent: readonly string[], dice: () => number): { shot: ShotName; inMs: number } {
  const stages = IS_INSIDE.has(deed) ? INSIDE : OUTSIDE
  const stage = stages.filter(s => ms >= s.from).at(-1) ?? stages[0]!
  const [least, most] = stage.pause
  const all = (Object.entries(stage.does) as [ShotName, number][]).filter(([s]) => s !== recent.at(-1) && (Object.keys(stage.does).length < 4 || s !== recent.at(-2)))
  let at = dice() * all.reduce((sum, [, n]) => sum + n, 0)
  const shot = all.find(([, n]) => (at -= n) <= 0)?.[0] ?? all[0]?.[0] ?? 'ponder'
  return { shot, inMs: Math.round(least + (most - least) * dice()) }
}

// He asks for you: soon, then later, and then he only waits. Nobody likes to be called all day.
export const NUDGES = [25_000, 60_000, 180_000]
export const RELIEF_MS = 20_000 // this long, and he is glad when it is over
export const AWAY_MS = 45 * 60_000 // this long, and he is glad to see you
