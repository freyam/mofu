// The side bar of Mofu: who lives above the prompt, and are they to be seen. The plugin reads the same file,
// ~/.claude/mofu/settings.json, and looks at it once a second. Nothing is sent. The other thing it does is in room.js: a few
// style rules for the Claude Code panel, so that the small animal beside the working word has room. It asks first.
const vscode = require("vscode");
const fs = require("fs");
const os = require("os");
const path = require("path");
const crypto = require("crypto");
const { setRoom } = require("./room");

const HOME = path.join(os.homedir(), ".claude", "mofu");
const SETTINGS = path.join(HOME, "settings.json");
const OWN = path.join(HOME, "characters");
const DRAW = "/mofu draw ";
const INSTALL = "claude plugin install mofu --marketplace freyam/mofu";
const DEFAULTS = { isHidden: false, hasMet: false, character: "collie", roomIn: "" };
const ID = /^[a-z0-9-]{1,40}$/;

function readSettings() {
  try {
    const s = JSON.parse(fs.readFileSync(SETTINGS, "utf8"));
    return {
      character: ID.test(s.character) ? s.character : DEFAULTS.character,
      isHidden: s.isHidden === true,
      hasMet: s.hasMet === true,
      // The Claude Code version whose panel has room for the small animal. The plugin draws it in no other.
      roomIn: typeof s.roomIn === "string" ? s.roomIn : "",
    };
  } catch {
    return { ...DEFAULTS };
  }
}

// By a second file and a rename, so the plugin never reads half of it.
function writeSettings(change) {
  const next = { ...readSettings(), ...change };
  fs.mkdirSync(HOME, { recursive: true });
  const half = `${SETTINGS}.${process.pid}`;
  fs.writeFileSync(half, JSON.stringify(next, null, 2) + "\n");
  fs.renameSync(half, SETTINGS);
}

function isInstalled() {
  try {
    const all = JSON.parse(fs.readFileSync(path.join(process.env.CLAUDE_CONFIG_DIR || path.join(os.homedir(), ".claude"), "plugins", "installed_plugins.json"), "utf8"));
    return Object.keys(all.plugins || {}).some((id) => id.startsWith("mofu@"));
  } catch {
    return false;
  }
}

// The same check that the plugin makes: whoever is in the list must also be able to come.
function crc32(b) {
  let c = -1;
  for (const x of b) {
    c ^= x;
    for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1));
  }
  return (c ^ -1) >>> 0;
}

// A file of Mofu begins with "MOFU", its kind (1 a character, 2 a world) and a version; then comes the length of its text, the
// text, the pictures, and a sum of all of it.
function open(file, kind) {
  const b = fs.readFileSync(file);
  if (b.toString("latin1", 0, 4) !== "MOFU" || b[4] !== kind || b[5] !== 1) return null;
  if (crc32(b.subarray(0, -4)) !== b.readUInt32BE(b.length - 4)) return null;
  const start = 12 + b.readUInt32BE(8);
  const png = (p) => `data:image/png;base64,${b.toString("base64", start + p.at, start + p.at + p.size)}`;
  return { info: JSON.parse(b.toString("utf8", 12, start)), png };
}

// The moves that somebody has on the planet.
function clipsOf({ info, png }) {
  const { hero } = info, out = {};
  for (const n of ["idle", "greet", "glad"]) {
    const c = hero.clips[n];
    if (!c) continue;
    const [w, h] = c.frame || hero.frame, [ax, ay] = c.anchor || hero.anchor;
    out[n] = { src: png(c), frames: c.frames, fps: c.fps, w, h, ax, ay };
  }
  return out;
}

// The world of somebody who was drawn here: what stands on their moon, and the colours of its ground.
function worldOf(id) {
  try {
    const { info, png } = open(path.join(OWN, `${id}.scene`), 2);
    const find = (on) => info.decor.find((d) => d.on === on && Math.abs(d.x - (on === "home" ? 46 : 306)) < 40);
    const stand = [["front", 40, 0.62], ["home", -42, 0.55]].flatMap(([on, at, size]) => {
      const p = info.pics[find(on)?.pic];
      return p ? [{ src: png(p), w: p.w, h: p.h, ax: p.ax, ay: p.ay, at, size }] : [];
    });
    return { stand, field: png(info.pics.field || info.pics[info.layers[3]]) };
  } catch {
    return {}; // Without a world of their own they have a grey moon.
  }
}

const seenOwn = new Map(); // reading them again and again is not needed: only when the file is new
function readOwn(file) {
  try {
    const at = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);
    const film = `${at(file)} ${at(file.replace(/char$/, "scene"))}`, had = seenOwn.get(file);
    if (had?.film === film) return had;
    const all = open(file, 1), id = path.basename(file, ".char");
    if (!all || !ID.test(id) || typeof all.info.name !== "string") return null;
    const { info } = all, f = info.faces || {};
    const one = { id, name: info.name.slice(0, 40), about: String(info.about || "").slice(0, 120), face: f.portrait || f.neutral || null, smile: f.smile || f.happy || null, isOwn: true, isDraft: info.draft === true, film, clips: clipsOf(all), ...worldOf(id) };
    seenOwn.set(file, one);
    return one;
  } catch {
    return null; // The plugin says what is wrong with it.
  }
}

function ownCharacters() {
  try {
    return fs.readdirSync(OWN).filter((n) => n.endsWith(".char")).sort().map((n) => readOwn(path.join(OWN, n))).filter(Boolean);
  } catch {
    return [];
  }
}

// The style rules change a file of another extension, so nothing happens before somebody says yes. The answer is the setting
// itself: once it is there, on or off, nobody is asked again.
let isAsking = false;
let isWaiting = false;
async function mayMakeRoom() {
  // Only what this person has set: a folder that somebody opens may not answer for them.
  const answer = vscode.workspace.getConfiguration("mofu").inspect("smallAnimal")?.globalValue;
  if (answer !== undefined) return answer;
  // Without the plugin there is no small animal, and nothing to ask for. It is asked when the plugin is there.
  isWaiting = !isInstalled();
  if (isAsking || isWaiting) return undefined;
  isAsking = true;
  const yes = "Yes, add it";
  const no = "No";
  const choice = await vscode.window.showInformationMessage(
    "Do you want a small animal beside the working word too? For that, Mofu adds a few style rules to the Claude Code extension on this computer. The setting mofu.smallAnimal takes them out again.", yes, no);
  isAsking = false;
  // Closed without an answer: nothing changes, and the question comes again with the next window.
  if (choice !== yes && choice !== no) return undefined;
  await vscode.workspace.getConfiguration("mofu").update("smallAnimal", choice === yes, vscode.ConfigurationTarget.Global);
  return undefined; // The change of the setting calls makeRoom again.
}

// The panel loads its styles when the window opens. So the plugin hears of the room only when the rules were there already.
async function makeRoom() {
  const claude = vscode.extensions.getExtension("anthropic.claude-code");
  if (!claude) return;
  const isOn = await mayMakeRoom();
  if (isOn === undefined) return;
  let answer = "unknown";
  try {
    answer = setRoom(claude.extensionPath, isOn);
  } catch (err) {
    console.warn(`Mofu: no room for the small animal: ${err.message}`);
  }
  const roomIn = isOn && answer === "ready" ? claude.packageJSON.version : "";
  if (readSettings().roomIn !== roomIn) writeSettings({ roomIn });
  if (answer !== "changed") return;
  const text = isOn ? "Mofu made room for the small animal beside the working word." : "Mofu took its style rules out of the Claude Code panel.";
  if (await vscode.window.showInformationMessage(`${text} Reload the window to see it.`, "Reload Window")) vscode.commands.executeCommand("workbench.action.reloadWindow");
}

class MofuView {
  constructor(root) {
    this.root = root;
    this.view = null;
  }

  state() {
    const read = (f) => JSON.parse(fs.readFileSync(path.join(this.root.fsPath, "media", f), "utf8"));
    this.map ||= read("planet.json");
    const seven = (this.seven ||= read("cast.json"));
    const { character } = readSettings();
    // Somebody who is still being drawn is only here while they stand on the stage.
    const own = ownCharacters().filter((c) => !seven.some((s) => s.id === c.id) && (!c.isDraft || c.id === character));
    return { ...readSettings(), isInstalled: isInstalled(), cast: [...seven, ...own], map: this.map };
  }

  send() {
    if (this.view?.visible) this.view.webview.postMessage(this.state());
  }

  resolveWebviewView(view) {
    this.view = view;
    const media = vscode.Uri.joinPath(this.root, "media");
    view.webview.options = { enableScripts: true, localResourceRoots: [media] };
    view.webview.html = this.html(view.webview, media);
    view.onDidChangeVisibility(() => this.send());
    view.onDidDispose(() => (this.view = null));
    view.webview.onDidReceiveMessage(async (m) => {
      if (m.type === "ready") return this.send();
      if (m.type === "draw") {
        await vscode.env.clipboard.writeText(DRAW);
        return vscode.window.showInformationMessage('Claude can draw one for you. Paste "/mofu draw" into the Claude Code chat, and say who you want, like "a red fox with a green scarf".');
      }
      if (m.type === "copy") {
        await vscode.env.clipboard.writeText(INSTALL);
        return vscode.window.setStatusBarMessage("Mofu: the install line is copied. Paste it in a terminal.", 5000);
      }
      try {
        if (m.type === "pick" && ID.test(m.id)) writeSettings({ character: m.id, isHidden: false, hasMet: true });
        if (m.type === "hide") writeSettings({ isHidden: m.isHidden === true });
      } catch (err) {
        vscode.window.showErrorMessage(`Mofu could not save your choice: ${err.message}`);
      }
      this.send();
    });
  }

  html(webview, media) {
    const nonce = crypto.randomBytes(16).toString("base64");
    const at = (f) => webview.asWebviewUri(vscode.Uri.joinPath(media, f));
    return fs
      .readFileSync(path.join(media.fsPath, "panel.html"), "utf8")
      .replace("{{planet}}", () => fs.readFileSync(path.join(media.fsPath, "planet.js"), "utf8"))
      .replaceAll("{{nonce}}", nonce)
      .replaceAll("{{csp}}", webview.cspSource)
      .replaceAll("{{media}}", String(at("")).replace(/\/?$/, "/"))
      .replaceAll("{{install}}", INSTALL);
  }
}

function activate(context) {
  const view = new MofuView(context.extensionUri);
  context.subscriptions.push(
    vscode.window.registerWebviewViewProvider("mofu.view", view),
    vscode.commands.registerCommand("mofu.show", () => vscode.commands.executeCommand("mofu.view.focus")),
    vscode.commands.registerCommand("mofu.toggle", () => {
      const isHidden = !readSettings().isHidden;
      writeSettings({ isHidden });
      view.send();
    })
  );
  // The plugin writes too: /mofu in the chat, a pick on the first run.
  const look = () => {
    view.send();
    if (isWaiting && isInstalled()) makeRoom();
  };
  fs.watchFile(SETTINGS, { interval: 1000 }, look);
  fs.watchFile(OWN, { interval: 1000 }, look); // somebody new was drawn, or changed
  context.subscriptions.push(
    { dispose: () => (fs.unwatchFile(SETTINGS, look), fs.unwatchFile(OWN, look)) },
    vscode.workspace.onDidChangeConfiguration((e) => e.affectsConfiguration("mofu.smallAnimal") && makeRoom()),
    vscode.extensions.onDidChange(makeRoom)
  );
  makeRoom();
}

module.exports = { activate, deactivate() {}, readOwn, readSettings };
