"""Write ASSETS.md and PROVENANCE.md for the pack (partly generated from the
clip data, so the tables always match the files).

Out: export/gysa-assets/ASSETS.md, PROVENANCE.md, LICENSE
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "export" / "gysa-assets"

INTRO = """# GYSA assets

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
"""

MOMENTS = """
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
"""

PROVENANCE = """# Provenance

Everything in this pack was made for GYSA from scratch, by code and by hand-edited pixel grids. No paid asset, stock asset, sample, font or third-party image was imported, traced, rendered or shipped. No paid study reference was bought or used. Public breed and gait facts (border collie markings, the walk, trot and gallop footfall orders) were written down in our own words and numbers.

Maker: Frey. Copyright 2026 Frey. Licence: MIT (see `LICENSE`).

Every file below is rebuilt by its script; the same input gives the same bytes. Paths are relative to the `art/` folder of the GYSA repository.

| Folder | What | Source |
| - | - | - |
| `sprites/` | All character clips (Moss, the pup, the sheep), normal, dark and night | `pipeline/anim/` (rig, poses, clips), `pipeline/sketch/` (the volume renderer, the hand-drawn head grid and expressions), `pipeline/export/sprites.py`, `pipeline/export/scenes.py` |
| `previews/` | GIF previews of the clips | `pipeline/export/sprites.py` with gifski |
| `backgrounds/` | Band layers and their time-of-day versions, `world.json` | `pipeline/world/` (layers, palettes), `pipeline/export/scenes.py` |
| `props/` | Meadow props and their time-of-day versions | `pipeline/world/props.py`, `pipeline/export/scenes.py` |
| `font/` | GYSA Chunky, GYSA Mini (glyphs drawn as pixel grids) | `pipeline/font/` |
| `brand/` | Mark, icon, logo head, lockups, SVGs | `pipeline/brand/build_brand.py`, `pipeline/brand/side_r3.py` |
| `ui/` | Chip, toast, debrief card, spinner, reactions, kennel art | `pipeline/brand/components.py` |
| `scenes/` | Scene stills, title card, README banner | `pipeline/export/scenes.py` |
| `audio/` | Bark, double bark, yip, baa (synthesised: formant voices and filtered noise, no samples) | `pipeline/audio/build_audio.py`, encoded with ffmpeg |
| `palettes/` | Golden meadow palette and time-of-day swaps | `pipeline/anim/palette.py`, `pipeline/world/palettes.py`, `pipeline/export/palettes.py` |
| `design/` | Model sheet | `pipeline/brand/model_sheet.py` |

Tools used (free): Python 3.13 with Pillow and numpy, fontTools, gifski, ffmpeg. Blender 5.3 was tested for the pipeline but no file in this pack comes from it.
"""

LICENSE = """MIT License

Copyright (c) 2026 Frey

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def clip_table(char, clips):
    rows = [f"\n### {char}\n", "| Clip | Frames | fps | Loop | Speed | Use |", "| - | - | - | - | - | - |"]
    for name, c in clips.items():
        rows.append(f"| `{name}` | {c['frames']} | {c['fps']} | {'yes' if c['loop'] else 'once'} | "
                    f"{c['speed_px_per_frame']} | {c.get('use') or c['notes']} |")
    return "\n".join(rows) + "\n"


def main():
    parts = [INTRO]
    for char in ("moss", "pup", "sheep"):
        clips = json.loads((PACK / "sprites" / char / "clips.json").read_text(encoding="utf-8"))
        parts.append(clip_table({"moss": "Moss", "pup": "The pup", "sheep": "The sheep"}[char], clips))
    parts.append(MOMENTS)
    (PACK / "ASSETS.md").write_text("".join(parts), encoding="utf-8")
    (PACK / "PROVENANCE.md").write_text(PROVENANCE, encoding="utf-8")
    (PACK / "LICENSE").write_text(LICENSE, encoding="utf-8")
    print("docs written")


if __name__ == "__main__":
    main()
