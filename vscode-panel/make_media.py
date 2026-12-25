"""The seven for the side bar, from the character files. The planet itself comes from art/pipeline/export/panel_planet.py.

Run after a change to a character: python3 -I vscode-panel/make_media.py, and then build.py
"""
import base64
import json
import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parents[1]
MEDIA = ROOT / "vscode-panel" / "media"
SEVEN = json.loads((ROOT / "plugin" / "packs" / "planet.json").read_text())["lands"]  # the way round the planet


def head(f):
    """Only the head: a heart or a spark in the air is not a part of it."""
    rows, seen = [list(r) for r in f["rows"]], set()
    for y in range(len(rows)):
        for x in range(len(rows[y])):
            if rows[y][x] == "." or (x, y) in seen:
                continue
            part, todo = [], [(x, y)]
            seen.add((x, y))
            while todo:
                a, b = todo.pop()
                part.append((a, b))
                for q in ((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if q not in seen and 0 <= q[1] < len(rows) and 0 <= q[0] < len(rows[q[1]]) and rows[q[1]][q[0]] != ".":
                        seen.add(q)
                        todo.append(q)
            if len(part) < 40:
                for a, b in part:
                    rows[b][a] = "."
    return {**f, "rows": ["".join(r) for r in rows]}


cast = []
for who in SEVEN:
    b = (ROOT / "plugin" / "packs" / f"{who}.char").read_bytes()
    start = 12 + struct.unpack(">I", b[8:12])[0]
    info = json.loads(b[12:start])
    hero, clips = info["hero"], {}
    for n in ("idle", "greet", "glad"):
        c = hero["clips"][n]
        (w, h), (ax, ay) = c.get("frame", hero["frame"]), c.get("anchor", hero["anchor"])
        png = b[start + c["at"]:start + c["at"] + c["size"]]
        clips[n] = {"src": "data:image/png;base64," + base64.b64encode(png).decode(), "frames": c["frames"], "fps": c["fps"], "w": w, "h": h, "ax": ax, "ay": ay}
    f = info["faces"]
    cast.append({"id": who, "name": info["name"], "about": info["about"], "face": head(f.get("portrait") or f["neutral"]), "smile": head(f.get("smile") or f["happy"]), "clips": clips})
(MEDIA / "cast.json").write_text(json.dumps(cast, separators=(",", ":")))
print(len(cast), "characters")
