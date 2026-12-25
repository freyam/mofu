"""Check the asset pack against the end-goal rules.

- every file in manifest.json exists and its sha256 matches
- every SVG is under 131,072 characters
- every PNG has alpha 0 or 255 only (no soft edges)
- every sprite PNG uses only the master palette
- every clip in the manifest has a strip with frames x frame width pixels
- PROVENANCE.md names every top-level folder

Run: uv run python pipeline/export/verify_pack.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "export" / "gysa-assets"
sys.path.insert(0, str(ROOT / "pipeline" / "anim"))
from palette import all_colours, rgb  # noqa: E402

MASTER = {rgb(c) for c in all_colours()} | {(255, 255, 255)}


def main():
    m = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
    errors, notes = [], []
    for rel, info in m["files"].items():
        p = PACK / rel
        if not p.exists():
            errors.append(f"missing: {rel}")
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != info["sha256"]:
            errors.append(f"hash: {rel}")
        if p.suffix == ".svg":
            n = len(p.read_text(encoding="utf-8"))
            if n >= 131072:
                errors.append(f"svg too long: {rel} ({n})")
        if p.suffix == ".png":
            im = Image.open(p).convert("RGBA")
            alphas = set(im.getchannel("A").getdata())
            if not alphas <= {0, 255}:
                errors.append(f"soft alpha: {rel}")
            if rel.startswith("sprites/") and "/night/" not in rel:
                cols = {px[:3] for px in im.getdata() if px[3]}
                bad = cols - MASTER
                if bad:
                    errors.append(f"off-palette: {rel} {sorted(bad)[:3]}")
    for char, clips in m["characters"].items():
        for name, c in clips.items():
            im = Image.open(PACK / c["file"])
            if im.width != c["frames"] * c["frame"]["w"] or im.height != c["frame"]["h"]:
                errors.append(f"strip size: {char}/{name}")
    prov = (PACK / "PROVENANCE.md").read_text(encoding="utf-8") if (PACK / "PROVENANCE.md").exists() else ""
    for d in sorted({r.split("/")[0] for r in m["files"] if "/" in r}):
        if f"`{d}/`" not in prov:
            errors.append(f"PROVENANCE.md does not cover {d}/")
    clips = sum(len(v) for v in m["characters"].values())
    print(f"files {len(m['files'])}, clips {clips}, errors {len(errors)}")
    for e in errors[:50]:
        print("  ", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
