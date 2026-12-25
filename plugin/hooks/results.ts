// Reads what a shell command says about tests and git. Only what the output states; no guesses.
import type { TestResult } from '../types'


const TEST_COMMAND =
  /\b(jest|vitest|pytest|py\.test|mocha|ava|rspec|phpunit|ctest|tox|nox|playwright test|node --test|(?:npm|pnpm|yarn|bun|deno|cargo|go|dotnet|mix|swift|zig build|make|just|mvn|gradle|\.\/gradlew|rake|rails)(?: run)?(?: -[-\w=]+)* (?:run )?(?:test|tests|t|nextest|check:test)\b[\w:-]*|cargo nextest|claude plugin test|unittest)\b/

export const isTestCommand = (command: string) => TEST_COMMAND.test(command)

const clean = (s: string) => s.replace(/\x1b\[[0-9;]*m/g, '')
const count = (text: string, re: RegExp) => {
  const m = [...text.matchAll(re)].at(-1)
  return m ? Number(m[1]) : null
}

export function readTests(output: string): TestResult | null {
  const text = clean(output)
  const answer = (passed: number | null, failed: number | null): TestResult | null =>
    passed === null && failed === null ? null : { passed: passed ?? 0, failed: failed ?? 0 }

  // Rust: one line per binary, so the lines add up.
  const rust = [...text.matchAll(/^test result: \w+\. (\d+) passed; (\d+) failed/gm)]
  if (rust.length) {
    return answer(rust.reduce((n, m) => n + Number(m[1]), 0), rust.reduce((n, m) => n + Number(m[2]), 0))
  }
  // pytest: "=== 2 failed, 48 passed in 1.2s ===", or the same bare with -q.
  const pytest = [...text.matchAll(/^(?:=+ )?((?:\d+ (?:failed|passed|errors?|skipped|xfailed|xpassed|deselected|warnings?)(?:, )?)+) in [\d.:]+ ?m?s/gm)].at(-1)?.[1]
  if (pytest) {
    return answer(count(pytest, /(\d+) passed/g), (count(pytest, /(\d+) failed/g) ?? 0) + (count(pytest, /(\d+) errors?/g) ?? 0))
  }
  // Jest and Vitest: "Tests:  1 failed, 9 passed, 10 total" / "Tests  1 failed | 9 passed (10)".
  const js = [...text.matchAll(/^\s*Tests:?\s+(.*(?:passed|failed).*)$/gm)].at(-1)?.[1]
  if (js) {
    return answer(count(js, /(\d+) passed/g), count(js, /(\d+) failed/g))
  }
  // Node's own runner: "# pass 9" / "ℹ pass 9".
  if (/^[#ℹ] pass \d+/m.test(text)) {
    return answer(count(text, /^[#ℹ] pass (\d+)/gm), count(text, /^[#ℹ] fail (\d+)/gm))
  }
  // Bun, and `claude plugin test`: " 9 pass" / " 1 fail".
  if (/^\s*\d+ pass(?:ed)?$/m.test(text) || /^\s*\d+ fail(?:ed)?$/m.test(text)) {
    return answer(count(text, /^\s*(\d+) pass(?:ed)?$/gm), count(text, /^\s*(\d+) fail(?:ed)?$/gm))
  }
  // Mocha: "9 passing (12ms)" / "1 failing".
  if (/^\s*\d+ passing\b/m.test(text)) {
    return answer(count(text, /^\s*(\d+) passing\b/gm), count(text, /^\s*(\d+) failing\b/gm))
  }
  // RSpec: "10 examples, 1 failure".
  const rspec = /(\d+) examples?, (\d+) failures?/.exec(text)
  if (rspec) {
    return answer(Number(rspec[1]) - Number(rspec[2]), Number(rspec[2]))
  }
  // Go: with -v a line per test; without it a line per package.
  const goPass = [...text.matchAll(/^\s*--- PASS: /gm)].length
  const goFail = [...text.matchAll(/^\s*--- FAIL: /gm)].length
  if (goPass || goFail) {
    return { passed: goPass, failed: goFail }
  }
  return null
}

export type GitNews = 'merged' | 'pushed'
// Only for a command that worked. A command that merely mentions the words in quotes does not count.
export function readGit(command: string): GitNews | null {
  const bare = command.replace(/<<-?\s*['"]?(\w+)['"]?[\s\S]*?^\s*\1$/gm, '').replace(/"(?:\\.|[^"\\])*"|'[^']*'/g, '""')
  const runs = (re: RegExp) => bare.split(/&&|\|\||;|\n|\|/).some(part => re.test(part.trim()))
  if (runs(/^gh pr merge\b/) && !/--auto\b/.test(bare)) return 'merged'
  if (runs(/^git (?:-C \S+ )?push\b/) && !/--dry-run\b|\s-n\b/.test(bare)) return 'pushed'
  return null
}
