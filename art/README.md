# The art of Mofu

This folder makes all the art and sound for Mofu. The pack below has the internal name GYSA, from before the product was called Mofu. It holds Moss the border collie, the pup, the sheep, the meadow, the GYSA fonts, the brand files and the UI art. Every pixel comes from the scripts and the plain-text pixel grids in `pipeline/`. No image editor file is the source of any asset, and no paid or third-party asset was used.

The built asset pack is in `export/gysa-assets/`. The plugin uses those files. `export/gysa-assets/ASSETS.md` tells the plugin how to use them: frame sizes, anchors, fps, which clip fits which moment, the palette and the themes.

## Quick start

You need:

- [uv](https://docs.astral.sh/uv/). It installs Python 3.13 and the locked packages (Pillow, numpy, fontTools).
- [gifski](https://gif.ski/) 1.34 or later, for the GIF previews and the README banner.
- ffmpeg, for the OGG and MP3 versions of the sounds.

```sh
cd art
uv sync
uv run python pipeline/export/build_pack.py     # about 2 minutes; --no-gifs is faster
uv run python pipeline/export/verify_pack.py    # must end with "errors 0"
```

## Folders

| Path | What it holds |
| - | - |
| `pipeline/` | All sources: Python scripts and plain-text pixel grids. |
| `export/gysa-assets/` | The built pack, with `manifest.json`, `ASSETS.md`, `PROVENANCE.md` and `LICENSE`. Never edit it by hand. Commit it after each build, so the plugin does not need Python. |
| `build/` | Intermediate output. Git ignores it. |

## Where each asset is drawn

| Asset | Source to edit |
| - | - |
| Master palette (Golden meadow, collar red) | `pipeline/anim/palette.py` |
| Time-of-day colour swaps | `pipeline/world/palettes.py` |
| Moss's head in the side view (the face of every side clip) | `HEAD` grid in `pipeline/sketch/handpass.py` |
| Expressions (ears, eyes, mouth) | `pipeline/sketch/expressions.py`, plus the clip faces in `pipeline/anim/mossrig.py` (`EXPR_FNS`) |
| Body, legs and tail volumes, and the renderer | `pipeline/sketch/moss_sketch.py` (renderer and base model), `pipeline/anim/mossrig.py` (the rig) |
| Key poses | `pipeline/anim/poses.py` |
| Moss's clips | `pipeline/anim/clips_moss.py` (the `CLIPS` table at the end) |
| Gait timing | `pipeline/anim/gaits.py` |
| Front, back and 3/4 views | `pipeline/anim/views.py`; the front head grid is in `pipeline/brand/front.py` |
| The pup | `pipeline/anim/clips_pup.py` and the `PUP` model in `mossrig.py` |
| The sheep | `pipeline/anim/clips_sheep.py` |
| Effects (hearts, sleep z, drops, dirt, sparkles) | `pipeline/anim/fx.py` |
| Props | `pipeline/world/props.py`, listed in `pipeline/world/build_world.py` |
| Background layers | `pipeline/world/layers.py` |
| Fonts | `pipeline/font/chunky.glyphs` and `pipeline/font/mini.glyphs` (one text grid per glyph), built by `pipeline/font/build_font.py` |
| One-colour marks, app icon, logo head | `pipeline/brand/side_r3.py` (`head`, `mark`, `icon`) |
| Brand file sizes, SVGs, wordmarks | `pipeline/brand/build_brand.py` |
| UI art (caption chip, toast, debrief card, spinner, reactions, kennel header) | `pipeline/brand/components.py` |
| Model sheet | `pipeline/brand/model_sheet.py` |
| Scenes, title card, README banner, night sprites | `pipeline/export/scenes.py` |
| Sounds (synthesised, no samples) | `pipeline/audio/build_audio.py` |
| Sprite strips, `clips.json`, GIF previews | `pipeline/export/sprites.py` |
| `ASSETS.md`, `PROVENANCE.md` and `LICENSE` in the pack | `pipeline/export/docs.py` |
| Pack version | `manifest()` in `pipeline/export/build_pack.py` |

## How the art is made

- Characters come from a small 2.5D renderer. Each body part is an ellipsoid volume with a depth and a normal. Light comes from the upper left in cel steps of the palette ramps. Outlines are darker tones of the area colour, not black.
- Faces are hand-drawn pixel grids. The renderer pastes them at whole-pixel offsets, so the face stays on model in every frame.
- In a grid, each letter is one palette colour (`PAL` in `pipeline/sketch/handpass.py`). A `.` is empty.
- The world draws into palette-index canvases (`pipeline/world/pix.py`). A time-of-day version is an index remap.
- Builds are deterministic. Random numbers always use a fixed seed, and no file holds a timestamp.

## Common changes

- Look at one clip quickly: `uv run python pipeline/anim/preview.py /tmp/preview moss trot`. It writes a zoomed strip and a GIF.
- Change a clip: edit its function in `clips_moss.py`, look at it with `preview.py`, then rebuild the pack.
- Add a clip: write a function that returns `clip(frames, fps=..., loop=..., speed=..., notes=..., events=..., hold=..., use=...)`, add it to `CLIPS`, and add it to the moments table in `pipeline/export/docs.py` if it fits a moment of a turn.
- Change a glyph: edit its block in the `.glyphs` file and rebuild. `build/font/report.json` lists the glyphs that the checks find weak.
- Do a hand pass on pixels: `pipeline/sketch/gridview.py` writes a zoomed image with a grid and coordinates.
- After a rig change, check that Moss at rest still matches the approved stand: `uv run python pipeline/anim/check_rest.py`.

## Rules

- Pixel rules: whole-number scale only, alpha 0 or 255, sprites use only the master palette, no orphan pixels, no jaggies, no pillow shading. `verify_pack.py` checks what a script can check. Look at everything else at 1x and zoomed.
- Every SVG stays under 131,072 characters, the limit of the Claude Code `Svg` element. The build fails if one is longer.
- The same input gives the same bytes. After a pipeline change, build twice and compare `manifest.json`. Across platforms, PNG bytes can differ (zlib) and OGG and MP3 bytes can differ (ffmpeg version), but the pixels and the WAV files are the same.
- Everything is our own work. Never import, trace or render a paid or third-party asset. Paid study references, if any, go in `reference/`, which git ignores and no script reads. List the source of every new asset in `PROVENANCE` in `pipeline/export/docs.py`.

## Licence

MIT, the same as the rest of the repository. Copyright 2026 Frey. The pack carries its own copy in `export/gysa-assets/LICENSE`.
