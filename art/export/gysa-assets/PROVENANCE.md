# Provenance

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
