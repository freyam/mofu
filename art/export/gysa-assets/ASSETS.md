# GYSA assets

The art and sound for GYSA: Moss the border collie, the pup, the sheep, the meadow, the fonts, the brand files and the UI art. Everything here was made from scratch for GYSA. See `PROVENANCE.md`. Licence: MIT (`LICENSE`).

The pack is built by the scripts in the `art/` folder of the GYSA repository. Do not edit these files by hand: change the source and rebuild (see `art/README.md`).

## What is in the pack

| Folder | Contents |
| - | - |
| `sprites/<char>/` | One PNG strip per clip, frames left to right. Indexed colour, index 0 is transparent. `clips.json` has the frame data. |
| `sprites/<char>/dark/` | The same strips with a rim light on the top and left outline, for dark editor themes (Moss and the pup). |
| `sprites/<char>/night/` | Night colours for the ambient clips. |
| `backgrounds/` | 5 band layers, 256 x 72, tileable left to right, with parallax factors in `world.json`. Sub-folders `morning/`, `golden/`, `night/` hold the same layers in other light. |
| `props/` | Meadow props (fence, gate, pen, barn, windmill, stick, bowls, sign, plants, sky). Sub-folders per time of day. Anchors are in `backgrounds/world.json`. |
| `font/` | GYSA Chunky and GYSA Mini: TTF, PNG atlas and JSON metrics. |
| `brand/` | The one-colour mark (16, 24 px, SVG with `currentColor`), the app icon (Moss from the side on a sky tile, 32 to 256 px, SVG), the logo head (`moss-head.png`, `moss-sticker.png`), Moss in every standing view, `moss.svg`, `logo128.png`, the lockups. |
| `ui/` | Caption chip, toast and debrief card (examples and 9-slice sources), the paw spinner, reaction busts, the kennel header art. |
| `scenes/` | The band scene at 4 times of day, the title card, the animated README banner. |
| `audio/` | Bark, double bark, pup yip, sheep baa (WAV, OGG, MP3). |
| `palettes/` | The locked palette as JSON, `.gpl` (Krita, GIMP, Inkscape), hex and a swatch PNG. Time-of-day colour swaps. |
| `previews/` | Every clip as a GIF at 4x on cream, for review. |
| `design/` | The model sheet. |
| `manifest.json` | Every file with its size and SHA-256, plus all clip data. |

## Pixel rules

- Scale by whole numbers only (1x, 2x, 3x ...). Use nearest-neighbour scaling. In CSS: `image-rendering: pixelated;`.
- Do not rotate or smooth the sprites. Alpha is 0 or 255 only.
- Position sprites on whole pixels of the scaled grid.
- Characters play at 12 fps. Ambient loops (sleep, the windmill, stars) play at 6 to 8 fps. Each clip states its fps.
- Moss and the pup face right. Mirror the strip for left (CSS `transform: scaleX(-1)`). The sheep face left.

## Frames and anchors

| Character | Frame (w x h) | Anchor (x, y) | Notes |
| - | - | - | - |
| Moss | 80 x 64 | 40, 61 | 12 px of head room for hops. Moss stands 49 px tall. |
| The pup | 56 x 44 | 28, 41 | About two thirds of Moss. |
| The sheep | 56 x 48 | 29, 45 | |

The anchor is the ground point under the body. Put the anchor on the band ground line (`ground_y` = 56 in the meadow layers). Frame x of a frame = index x frame width.

## Movement

Gaits play in place. `speed_px_per_frame` in `clips.json` says how far to move the sprite on each frame so the paws do not slide. Negative speed means "moves left" (the sheep). Herding arcs, run-off-and-back and circling are paths: move a gait clip along the path. When the direction changes, play `turn` (or `turn_away` at the far side of an arc), then use the mirrored strips. Both turns go through a 3/4 view. `circle` has the side, 3/4, front and back views built in: move the sprite round a small ellipse while it plays. `walk_toward` and `walk_away` play in place: move the sprite a little down or up the band, or keep it still.

## Events and holds

- `events`: a frame index and a name, for example `{"2": "bark"}`. Play the sound on that frame (sound is off by default).
- `hold`: a frame range the plugin can repeat while it waits (for example the head tilt while a question is open).
- `loop: false` clips play once. Then go to a rest clip (`idle`, `sit`, `lie`).

## Clips

### Moss

| Clip | Frames | fps | Loop | Speed | Use |
| - | - | - | - | - | - |
| `turn` | 7 | 12 | once | 0.0 | Any change of direction. Mirror the strip to turn from left to right. Then use the mirrored strips. |
| `turn_away` | 7 | 12 | once | 0.0 | A change of direction at the far side of a circle or an arc (the turn away from the viewer). |
| `circle` | 16 | 12 | yes | 0.0 | Circle and gather: an error; gathering the sheep. The plugin moves the sprite round an ellipse (about 3 px per frame). |
| `look_back` | 24 | 12 | yes | 0.0 | Watches over a long run in the background; the end of a session at dusk. |
| `walk_toward` | 8 | 12 | yes | 0.0 | Comes forward to the user: an answer is ready, a question for the user. The plugin moves the sprite down the band by about 0.5 px per frame, or keeps it still. |
| `walk_away` | 8 | 12 | yes | 0.0 | Goes back out into the field after a task. The plugin moves the sprite up the band by about 0.5 px per frame, or keeps it still. |
| `drink` | 8 | 12 | yes | 0.0 | A pause; after a long run. |
| `carry` | 8 | 12 | yes | 2.25 | Comes back with the stick: the result of a long task arrives. |
| `idle` | 24 | 12 | yes | 0.0 | Default rest. Between turns. |
| `walk` | 12 | 12 | yes | 0.81 | Slow moves: going to the pen, coming back. |
| `trot` | 8 | 12 | yes | 2.25 | Everyday travel while Claude works. Herding arcs (the plugin moves the sprite on the arc). |
| `gallop` | 8 | 12 | yes | 5.263 | Zoomies, fast runs, run off for the stick. |
| `stalk` | 16 | 12 | yes | 0.391 | Long tool runs; stalking the sheep before a gather. |
| `sit_down` | 6 | 12 | once | 0.0 | Before a wait. |
| `sit` | 24 | 12 | yes | 0.0 | Waiting for you: a permission prompt. |
| `sit_wait` | 32 | 12 | yes | 0.0 | A question or an answer that waits for you. |
| `stand_up` | 5 | 12 | once | 0.0 | Sit to stand. |
| `lie_down` | 8 | 12 | once | 0.0 | Stand to lie down. |
| `lie` | 24 | 12 | yes | 0.0 | Idle for a while. |
| `nap` | 14 | 12 | once | 0.0 | Lie to sleep: the eyes get heavy, the head goes down. |
| `sleep` | 16 | 8 | yes | 0.0 | Long idle, night, after the session ends. |
| `wake_up` | 15 | 12 | once | 0.0 | A new prompt after a long idle. |
| `crouch_down` | 5 | 12 | once | 0.0 | Stand into the eye. |
| `the_eye` | 16 | 12 | yes | 0.0 | Focus: Claude reads files or thinks. Also before a gather. |
| `play_bow` | 16 | 12 | yes | 0.0 | A task done fast; the start of a session. |
| `wag_slow` | 12 | 12 | yes | 0.0 | Calm good news. |
| `wag` | 8 | 12 | yes | 0.0 | A tool call works. |
| `wag_fast` | 4 | 12 | yes | 0.0 | Tests pass; a big win. |
| `tilt` | 18 | 12 | yes | 0.0 | Claude asks a question. An error that needs a look. |
| `bark` | 8 | 12 | yes | 0.0 | Done: the turn ends. A sheep gets away. |
| `blep` | 24 | 12 | yes | 0.0 | Just because. Rare idle variety. |
| `happy_hop` | 10 | 12 | once | 0.0 | Tests pass. You say thanks. |
| `shake` | 13 | 12 | once | 0.0 | Shakes off an error. After a drink or a dig. |
| `sneeze` | 10 | 12 | once | 0.0 | Dust: a big search or a long log. |
| `sniff` | 12 | 12 | yes | 0.0 | Search and grep. |
| `dig` | 8 | 12 | yes | 0.0 | Deep work: a long build or a refactor. |
| `jump` | 14 | 12 | once | 0.0 | Clears a blocker. Plays over a fence prop; the plugin moves the sprite about 2 px per airborne frame. |
| `stretch` | 21 | 12 | once | 0.0 | The start of a session. Wake up. |
| `spin` | 12 | 12 | once | 0.0 | A big success: a PR merged, all tests green. |

### The pup

| Clip | Frames | fps | Loop | Speed | Use |
| - | - | - | - | - | - |
| `herd` | 12 | 12 | yes | 1.133 | Helps Moss herd: follows the sheep on the arc. The plugin moves the sprite. |
| `idle` | 24 | 12 | yes | 0.0 | Rest, beside Moss. |
| `walk` | 10 | 12 | yes | 0.437 | A short-legged puppy walk. |
| `trot` | 6 | 12 | yes | 1.36 | Follows Moss. Herds (the plugin moves the sprite on the arc). |
| `sit` | 24 | 12 | yes | 0.0 | Waits with Moss. |
| `sleep` | 16 | 8 | yes | 0.0 | Night and long idle. |
| `tumble` | 12 | 12 | once | 0.0 | An error, but cute: a failed build that is easy to fix. |

### The sheep

| Clip | Frames | fps | Loop | Speed | Use |
| - | - | - | - | - | - |
| `hop_in` | 14 | 12 | once | 0.0 | A sheep enters the pen: a task is done. Put the frame so the hop crosses the gate sill. |
| `idle` | 24 | 12 | yes | 0.0 | Sheep waiting in the field or the pen. |
| `graze` | 16 | 12 | yes | 0.0 | Idle sheep. A file read in the background. |
| `walk` | 8 | 12 | yes | -0.536 | Sheep that wander; sheep that walk into the pen. |
| `run` | 6 | 12 | yes | -1.5 | Sheep herded by Moss; the named sheep running off. |
| `scatter` | 8 | 12 | once | 0.0 | A sheep gets away: an error or a new bug. |
| `named_idle` | 24 | 12 | yes | 0.0 | Sheep waiting in the field or the pen. |
| `named_graze` | 16 | 12 | yes | 0.0 | Idle sheep. A file read in the background. |
| `named_run` | 6 | 12 | yes | -1.5 | Sheep herded by Moss; the named sheep running off. |
| `escape` | 17 | 12 | yes | -1.5 | A bug that comes back. |

## Which clip for which moment

| Moment in a turn | Moss | Others |
| - | - | - |
| Rest between turns | `idle`, `wag_slow`, `blep` (rare) | sheep `graze`, pup `idle` |
| New prompt | `wake_up` or `stretch`, then `trot` | |
| Claude reads or thinks | `the_eye`, `stalk` | |
| Search, grep | `sniff` | |
| Long build, refactor | `dig` | |
| Tool call works | `wag` | |
| Waiting for you (permission, question) | `sit_down`, then `sit_wait` (hold the tilt) | |
| Question from Claude | `tilt` | |
| Error | `shake` or `tilt` | sheep `scatter`, pup `tumble` |
| A bug that comes back | herd with `trot`/`gallop` | the named sheep `escape`, pup `herd` |
| Error that needs a gather | `circle` (move the sprite round a small ellipse) | sheep `run`, pup `herd` |
| Direction change | `turn` (toward the viewer) or `turn_away`, then the mirrored strips | |
| Task done, result stored | `bark` | sheep `hop_in` (into the pen) |
| Answer ready, comes to the user | frames 0-3 of `turn`, `walk_toward`, frames 4-6 of `turn` | |
| Back to the field after a task | frames 0-3 of `turn_away`, `walk_away`, frames 4-6 of `turn_away` | |
| Long run in the background, dusk | `look_back` | |
| Tests pass | `happy_hop`, `wag_fast` | |
| Big win (PR merged, all green) | `spin`, `play_bow` | |
| Turn done | `bark` | |
| A long task returns | `gallop` off, `carry` back | |
| Long idle, night | `lie_down`, `nap`, `sleep` (night strips) | pup `sleep` |

## Palette and themes

- `palettes/golden-meadow.json` is the locked palette. Sprites use only these colours.
- Light theme: use the normal strips. Dark theme: use `dark/` (rim light). High contrast: use `dark/` on black.
- Time of day: `palettes/time-of-day.json` maps each world colour to its morning, golden-hour or night colour. The pre-mapped layers and props are in the sub-folders. `character_night_suggested` maps the character colours; the night strips use it.

## Motion budget hints

- Keep one character clip and at most two ambient loops running at once.
- Pause all motion when the editor is not focused or when the OS asks for reduced motion. Then show the first frame of `idle` (or of `sleep` at night).
- The meadow layers can stay still. The windmill (4 frames) and the clouds (slow drift) are optional.

## Fonts

- GYSA Chunky: titles and the wordmark. 11 px line, cap height 9. Use at 11, 22, 33 px ... (whole multiples).
- GYSA Mini: captions and chips. 9 px line, cap height 7. Use at 9, 18, 27 px ...
- Symbols are at U+E000 to U+E00D: paw, heart, bone, star, check, cross, sheep, clock, arrow right, arrow left, dot, lightning, drop, zzz.

## UI art

- Caption chip: 9-slice, 7 px caps. Paw icon in collar red, text in Mini.
- Toast: 9-slice with 5 px corners. Title in Chunky, one line in Mini.
- Debrief card: `debrief-*-blank.png`. Title at (8, 3) in Chunky, `#fffaf2`. Lines from (8, 21), one every 12 px, symbol then text at x 20.
- GIF cutaway sign: `props/sign_board.png`, text area in `world.json`.
