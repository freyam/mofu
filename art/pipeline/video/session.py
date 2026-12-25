"""The window of the launch film, always the same one: first with nobody in it, then with the plugin's own strip. One prompt, from
the first letter to the green tests, and three wishes.

What Claude says is written for the film. The code, the changes and the test results are real (session/shop), and the
plugin's code draws the strip (session/strip.ts), at its own pace. A browser draws the window. Needs bun, and playwright with its chromium.

Run: uv run --with playwright python pipeline/video/session.py [seconds ...]     into build/session; with seconds: only a sheet of those (under 0: of the first window)
"""
from __future__ import annotations

import asyncio
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from beats import ASK, BAR, BEAT, COMMAND, DRAWN_IN, SESSION, SPACE, WISHES

HERE = Path(__file__).resolve().parent / "session"
OUT = HERE.parents[2] / "build" / "session"
FPS = 30
CURSOR = (144 * 8, 95 * 8)  # where the cursor stands when the planet is a farm again
ALONE = 2 * BAR  # so long is the first window
OPEN, UP, AWAY = (11 * BEAT - ALONE, 12.6 * BEAT - ALONE), 14 * BEAT - ALONE, 14.2  # the farm opens; the cursor leaves the prompt, there (seconds) and with the superhero (beats)


def tests(version):
    """The real answer of the test runner for this version of the code."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "src").mkdir(), (d / "test").mkdir()
        for f in ("cart.ts", "shipping.ts"):
            (d / "src" / f).write_text((HERE / "shop" / f).read_text())
        (d / "src" / "checkout.ts").write_text((HERE / "shop" / f"checkout.{version}.ts").read_text())
        (d / "test" / "checkout.test.ts").write_text((HERE / "shop" / "checkout.test.ts").read_text())
        r = subprocess.run(["bun", "test"], cwd=d, capture_output=True, text=True)
    lines = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip() and not ln.startswith(("(pass)", "bun test", "test/", "Ran", " 48 expect"))]
    return "\n".join(ln.split(" [")[0] for ln in lines)


def page():
    with tempfile.NamedTemporaryFile(suffix=".json") as f:
        at = ASK - SESSION
        drawn = [[at + n[4] * BEAT, str(HERE.parent / "drawn" / f"{w[0]}.char")] for w, n in zip(WISHES, WISHES[1:])]
        subprocess.run(["bun", str(HERE / "strip.ts"), f.name, json.dumps(drawn)], check=True, stdout=subprocess.DEVNULL)
        data = json.loads(Path(f.name).read_text())
    data |= {"out1": tests(1), "out2": tests(2), "cursor": CURSOR, "alone": "fix the checkout test", "open": OPEN, "up": UP, "away": at + AWAY * BEAT, "command": COMMAND}
    data["wishes"] = [{"said": COMMAND + wish, "command": at + (first - 1) * BEAT, "quick": .9 * BEAT, "first": at + first * BEAT, "sent": at + sent * BEAT, "there": at + (sent + DRAWN_IN) * BEAT} for _, wish, _, first, sent, _ in WISHES]
    OUT.mkdir(parents=True, exist_ok=True)
    import planet
    Image.fromarray(planet.space()).save(OUT / "space.png")
    f = OUT / "page.html"
    f.write_text((HERE / "page.html").read_text().replace("/*DATA*/null", json.dumps(data).replace("</", "<\\/")))
    return f


async def shoot(moments, save, hands=6):
    """save(i, picture, places) for each of the moments, in seconds of the scene. Under 0: the first window, which begins at -100."""
    from playwright.async_api import async_playwright
    url = page().as_uri()
    todo = list(enumerate(moments))
    async with async_playwright() as pw:
        # the browser that is there, also when playwright itself is newer
        found = sorted((Path.home() / ".cache/ms-playwright").glob("chromium_headless_shell-*/*/chrome-headless-shell"))
        browser = await pw.chromium.launch(executable_path=str(found[-1]) if found else None, args=["--allow-file-access-from-files"])

        async def hand(k):
            p = await browser.new_page(viewport={"width": 1920, "height": 1080}, color_scheme="dark")
            p.on("pageerror", lambda e: print("page:", e))
            await p.goto(url)
            await p.evaluate("document.fonts.ready")
            await p.wait_for_timeout(300)
            for i, s in todo[k::hands]:
                places = await p.evaluate("s => s < 0 ? frame(s + 100, true) : frame(s)", s)
                save(i, np.asarray(Image.open(io.BytesIO(await p.screenshot())).convert("RGB")), places)
        await asyncio.gather(*[hand(k) for k in range(hands)])
        await browser.close()


def main():
    ask = [float(a) for a in sys.argv[1:]]
    if ask:
        cols = 3
        s = Image.new("RGB", (cols * 964, -(-len(ask) // cols) * 544))
        asyncio.run(shoot(ask, lambda i, a, _: s.paste(Image.fromarray(a).resize((960, 540)), (i % cols * 964, i // cols * 544))))
        s.save(OUT / "sheet.png")
        return
    first, n = round(ALONE * FPS) + 1, round((SPACE - SESSION) * FPS) + 1
    names = [f"alone-{i:04}" for i in range(first)] + [f"{i:04}" for i in range(n)]
    where = {}

    def save(i, a, places):
        Image.fromarray(a).save(OUT / f"{names[i]}.png", compress_level=1)
        where[names[i]] = places

    asyncio.run(shoot([-100 + i / FPS for i in range(first)] + [i / FPS for i in range(n)], save))
    (OUT / "places.json").write_text(json.dumps(where))
    for old in OUT.glob("*[0-9].png"):
        if old.stem not in where:
            old.unlink()
    print(len(where), "frames in", OUT)


if __name__ == "__main__":
    main()
