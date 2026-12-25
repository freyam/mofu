// VS Code runs this once after the side bar was uninstalled: the style rules leave every Claude Code beside it.
const fs = require("fs");
const os = require("os");
const path = require("path");
const { setRoom } = require("./room");

const home = path.join(__dirname, "..");
for (const name of fs.readdirSync(home).filter((n) => n.startsWith("anthropic.claude-code-"))) {
  try {
    setRoom(path.join(home, name), false);
  } catch {
    // One that cannot be changed stays as it is.
  }
}
const file = path.join(os.homedir(), ".claude", "mofu", "settings.json");
try {
  const now = JSON.parse(fs.readFileSync(file, "utf8"));
  // Empty, and not taken out: a session that is open reads it, and stops drawing the small animal.
  if (now.roomIn) fs.writeFileSync(file, JSON.stringify({ ...now, roomIn: "" }, null, 2) + "\n");
} catch {
  // No settings, nothing to say.
}
