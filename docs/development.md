# Mofu: development notes

Troubleshooting and how the parts work. The product overview is in the README.

```
├── .claude-plugin/marketplace.json   the marketplace "mofu", with one plugin: mofu
├── art/                              the art pipeline and the built asset pack (see art/README.md)
├── assets/                           the pictures of the README
├── vscode-panel/                     the side bar for VS Code: pick a character, hide or show; `room.js` makes room for the small animal
└── plugin/                           the Claude Code plugin (a mod: no hooks scripts, no runtime to install)
    ├── hooks/register.tsx            the hooks, the clock, the store: events in, drawings out
    ├── hooks/director.ts             which shot plays, how long it holds, and how the hero gets there
    ├── hooks/mind.ts                 what a command is for, and what he does during a long wait
    ├── hooks/small.ts                the helper beside the working word: what Claude does in this very second
    ├── hooks/body.ts                 the habits at rest: what he does when nobody asks for anything
    ├── hooks/motor.ts                a long rest: a still picture now and then, in place of a moving one
    ├── hooks/flock.ts                changed files and subagents to items and helpers
    ├── hooks/results.ts              reads test output and git commands
    ├── hooks/scenes.ts               the live scene and the 6 demo scenes
    ├── hooks/stage.ts                a scene to one SVG
    ├── hooks/face.ts                 the character's face for the terminal
    ├── hooks/pack.ts                 reads .char and .scene files (see docs/characters.md)
    ├── draw/                         what /mofu draw gives to Claude: GUIDE.md, the tool draw.py, and Miso and Mochi's village as the examples
    ├── packs/                        generated: a .char and a .scene for each character
    ├── tests/                        run with: claude plugin test plugin
    └── types/index.d.ts              the state contract and the shared types
```

What you pick is in `~/.claude/mofu/settings.json`. The plugin writes it, the side bar writes it, and every session looks at it once a second. Your own characters go into `~/.claude/mofu/characters/`.

## When something is missing

- Nobody there: `claude plugin list` must show `mofu@mofu` as enabled. Type `/mofu` to call them back if they are hidden.

## Working on it

- `claude plugin marketplace add <this folder>` installs from the folder, and `/reload-plugins` picks up edits.
- `claude plugin validate plugin` checks types too. `claude plugin test plugin` runs the tests.
- After a change to the art pack: `cd art && uv run python pipeline/export/pack_day_one.py`.
- After a change to the golden, the cat or their scenes (`art/pipeline/cast/`): `cd art && uv run python pipeline/cast/acts.py && uv run python pipeline/export/pack_cast.py`. It takes about 20 seconds; both scripts take names, like `samoyed`, to build only a part.
- After a change to the README or to how a character looks: `cd art && uv run python pipeline/export/readme_media.py` draws the README pictures (it needs gifski) and copies the README to `plugin/`.
- After a change to `critter.py`, `motion.py`, `joins.py`, `packfile.py` or `worlds.py`: `cd art && uv run python pipeline/export/kit.py` copies them into `plugin/draw`.
- The planet: `cd art && uv run python pipeline/export/panel_planet.py`. It makes the ground and everything that stands on it from `pipeline/video/planet.py`, for the side bar (`vscode-panel/media`) and for `/mofu choose` (`plugin/packs/planet.json`). The side bar paints it on a canvas and can turn it by hand (`media/planet.js`); in the chat each position is one drawing of about 55 KB (`planet.ts`), and it turns in at most nine of them. Then run `make_media.py` and `build.py` for the side bar, and `for_tests()` of `pack_day_one.py` for the tests.
- The posters, the preview picture for GitHub (`assets/social.png`) and the planet at the top of the README (`assets/title.webp`, about three minutes): `cd art && uv run python pipeline/brand/poster.py`. The posters go into `launch/`.
- After a change to Mofu itself (`doodle.py`) or the logo: `cd art && uv run python pipeline/brand/mofu.py`. It makes the logo, and the icons.

- After a change to a character or under `vscode-panel/`: `python3 -I vscode-panel/make_media.py && python3 -I vscode-panel/build.py`.
- `art/draw.py` makes a character file from PNG strips, for people who draw their own (docs/draw-your-own.md). It uses `packfile.py` and the colours of the hour from `places.py`.
- The launch film: `cd art && uv run --with playwright python pipeline/video/session.py && uv run python pipeline/video/music.py <sound.wav> && uv run python pipeline/video/company.py <film.mp4> <sound.wav>`. It takes about five minutes. The film reads the animals and the lands from `plugin/packs`. The three that move in after `/mofu draw` are in `pipeline/video/drawn`. `session.py` draws the part in the Claude Code window: the plugin's own code makes the strips, and a browser draws the window around them (it needs bun and a Chromium for playwright).

## Drawing

- Every picture is one `Svg` with the sprite strips inside as PNG data. VS Code shows only the alt text of an `Image`.
- Claude Code paints an SVG into a canvas, and repaints it about 30 times a second as long as the source contains any animation (`<animate`, `<set`, `animation:`), and only while somebody can see it. So the picture moves by itself for as long as Claude works and for the first minutes of a rest (`PLAY_MS`). Measured in the real chat with 2.1.358: while Claude works, it makes no difference that can be measured, and a chat that is covered or in another tab costs nothing.
- A long rest gets the slow way (`motor.ts`): a still picture twice a second, painted once. Each one is a round trip to the plugin with the whole drawing, so it is only good for a few pictures a second. A chat that does not come for its pictures gets no more of them until it does (`seen` in register.tsx).
- `mind.ts` reads what a shell command is for (`deedOf`), without what is in quotes and in here-documents, and says what he does while the same thing goes on (`meanwhile`): in thought when Claude thinks, and in suspense when something runs. Between two tools the `mode` of the working line says if Claude thinks, answers or writes the arguments of a tool, so Mofu does not have to stand in the stream of the answer. On 26,000 real commands, 12% stay a plain `run`, and those are scripts.
- `body.ts` has the habits at rest: what he may do in which minute, who likes what, and never one of the last three. They are shots like all others, so any news cuts them short.
- The chat gives each plugin a budget of drawing time and shows "Picture too heavy to draw" beyond it. Drawings are 20,000 to 42,000 characters; the hard limit is 131,072.
- The chat resolves `prefers-color-scheme` to the VS Code theme, so the drawing alone picks the right strip.
- A redraw does not start the animation over: each actor gets the time since its first part began, and delays go negative.
- The meadow fills the panel. The drawing is wider than the panel, with `preserveAspectRatio="xMinYMid slice"`, so the chat crops it and never stretches it. `landFor` in stage.ts guesses the panel's pixels from its text columns to put the scene in the middle.
- The size follows the panel (`scaleFor` in stage.ts): 4/3 CSS px per sprite pixel in general, 2/3 in a panel under about 340 px, 2 above about 1500 px. At 150% display scale that is 2, 1 and 3 screen pixels, so the art stays sharp.
