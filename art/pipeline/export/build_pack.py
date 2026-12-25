"""Build the whole asset pack into export/gysa-assets/ and write manifest.json.

Run: uv run python pipeline/export/build_pack.py [--no-gifs]
Then: uv run python pipeline/export/verify_pack.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "export" / "gysa-assets"
PY = [sys.executable, "-W", "ignore"]
PRE = ["pipeline/font/build_font.py", "pipeline/world/build_world.py"]
STEPS = [
    "pipeline/export/palettes.py",
    "pipeline/brand/build_brand.py",
    "pipeline/brand/components.py",
    "pipeline/brand/model_sheet.py",
    "pipeline/audio/build_audio.py",
    "pipeline/export/scenes.py",
]
SKIP_COPY = {"report.json"}


def run(script, *args):
    print(">", script, *args, flush=True)
    subprocess.run(PY + [str(ROOT / script), *args], check=True, cwd=ROOT)


def copy_tree(src: Path, dst: Path, pattern="*"):
    if not src.exists():
        print("  missing:", src)
        return 0
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    n = 0
    for f in sorted(src.rglob(pattern)):
        if f.is_file() and f.name not in SKIP_COPY and not f.name.startswith("specimen"):
            out = dst / f.relative_to(src)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, out)
            n += 1
    return n


def sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest():
    m = {
        "name": "gysa-assets",
        "version": "1.0.0",
        "made_by": "Frey",
        "copyright": "Copyright 2026 Frey",
        "licence": "MIT",
        "palette": "palettes/golden-meadow.json",
        "pixel_rules": {"scale": "integer only, nearest neighbour", "alpha": "0 or 255", "fps": {"characters": 12,
                                                                                                 "ambient": 8}},
        "characters": {},
        "files": {},
    }
    for char in ("moss", "pup", "sheep"):
        cj = PACK / "sprites" / char / "clips.json"
        if cj.exists():
            m["characters"][char] = json.loads(cj.read_text(encoding="utf-8"))
    for sub in ("brand", "ui", "audio", "font", "props", "backgrounds", "scenes"):
        for meta in sorted((PACK / sub).glob("*.json")) if (PACK / sub).exists() else []:
            m.setdefault("sections", {})[f"{sub}/{meta.name}"] = json.loads(meta.read_text(encoding="utf-8"))
    for f in sorted(PACK.rglob("*")):
        if f.is_file() and f.name != "manifest.json":
            rel = f.relative_to(PACK).as_posix()
            m["files"][rel] = {"bytes": f.stat().st_size, "sha256": sha(f)}
    (PACK / "manifest.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
    print("manifest:", len(m["files"]), "files")


def main():
    gifs = "--no-gifs" not in sys.argv
    PACK.mkdir(parents=True, exist_ok=True)
    for s in PRE:
        run(s)
    run("pipeline/export/sprites.py", *([] if gifs else ["--no-gifs"]))
    # copy the font and the world first: scenes.py adds time-of-day sets into these folders
    print("font files:", copy_tree(ROOT / "build" / "font", PACK / "font"))
    print("props:", copy_tree(ROOT / "build" / "world" / "props", PACK / "props"))
    print("layers:", copy_tree(ROOT / "build" / "world" / "layers", PACK / "backgrounds"))
    shutil.copyfile(ROOT / "build" / "world" / "world.json", PACK / "backgrounds" / "world.json")
    for s in STEPS:
        run(s)
    run("pipeline/export/docs.py")
    manifest()


if __name__ == "__main__":
    main()
