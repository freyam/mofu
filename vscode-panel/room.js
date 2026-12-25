// The small animal beside the working word needs more room than Claude Code gives to that line: when the chat is longer
// than the panel, the line shrinks to one row of text, and what a plugin draws there covers the line above it.
// This adds a few style rules to the end of the two style files of the Claude Code panel, between two marks, and takes them out
// again. Nothing else in the file changes, and no code is touched. The rules only reach what Mofu alone has drawn.
const fs = require("fs");
const path = require("path");

const START = "\n/*mofu:start*/\n";
const END = "\n/*mofu:end*/\n";
const SHEETS = ["index.css", "newLook.css"]; // the panel uses one of them: the usual look, or the new one
const KNOWN = ["spinnerRow_", "data-engine-site"]; // what the rules hold on to. Without it, this Claude Code is built differently

const LINE = '[data-engine-site="Spinner"]';
const BAND = '[data-engine-site="AbovePrompt"]';
const ONLY = "[data-engine-mark]:not(:has(bdi ~ bdi))"; // a label with one name: nobody else has a part in the drawing
const RULES = `
[class*="spinnerRow_"]:has(${LINE} img[alt="Mofu"]) { flex-shrink: 0 !important; }
${ONLY}:has(+ ${LINE} img[alt="Mofu"]), ${ONLY}:has(+ ${BAND} img[alt^="Mofu: "]) { display: none !important; }
:has(> ${LINE} img[alt="Mofu"]) { border-color: transparent !important; background: none !important; }
${ONLY} + ${LINE}:has(img[alt="Mofu"]) { background: none !important; }
`.trim();

function without(css) {
  const a = css.indexOf(START);
  const b = css.indexOf(END, a);
  return a < 0 || b < 0 ? css : css.slice(0, a) + css.slice(b + END.length);
}

function write(file, text) {
  const half = `${file}.mofu-${process.pid}`;
  fs.writeFileSync(half, text, { mode: fs.statSync(file).mode });
  fs.renameSync(half, file);
}

// Answers "ready" (the rules were there already), "changed", or "unknown" (not a Claude Code that this knows: nothing is written).
function setRoom(claude, isOn) {
  const files = SHEETS.map((n) => path.join(claude, "webview", n)).filter((f) => fs.existsSync(f));
  const now = files.map((f) => ({ file: f, css: fs.readFileSync(f, "utf8") }));
  if (isOn && (!now.length || now.some(({ css }) => KNOWN.some((k) => !css.includes(k))))) return "unknown";
  let answer = "ready";
  for (const { file, css } of now) {
    const next = isOn ? without(css) + START + RULES + END : without(css);
    if (next === css) continue;
    write(file, next);
    answer = "changed";
  }
  return answer;
}

module.exports = { setRoom, RULES };
