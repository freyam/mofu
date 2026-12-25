"""Studio review: render clips to a zoomed strip (and a GIF) in a scratch folder.

Run: uv run python pipeline/anim/preview.py <out dir> <char> <clip> [<clip> ...]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import characters  # noqa: E402

BG = (251, 241, 226, 255)


def strip(frames, scale, cols=None):
    w, h = frames[0].size
    cols = cols or len(frames)
    rows = (len(frames) + cols - 1) // cols
    out = Image.new("RGBA", (cols * (w + 1), rows * (h + 1)), (220, 205, 185, 255))
    for i, f in enumerate(frames):
        cell = Image.new("RGBA", (w, h), BG)
        cell.alpha_composite(f)
        out.alpha_composite(cell, ((i % cols) * (w + 1), (i // cols) * (h + 1)))
    return out.resize((out.width * scale, out.height * scale), Image.NEAREST)


def main():
    out = Path(sys.argv[1])
    char = sys.argv[2]
    for name in sys.argv[3:]:
        c, frames = characters.render_clip(char, name)
        strip(frames, 5, cols=min(len(frames), 8)).save(out / f"{char}-{name}.png")
        gif_frames = out / f"_{name}"
        gif_frames.mkdir(exist_ok=True)
        files = []
        for i, f in enumerate(frames):
            cell = Image.new("RGBA", f.size, BG)
            cell.alpha_composite(f)
            p = gif_frames / f"{i:03d}.png"
            cell.resize((f.width * 4, f.height * 4), Image.NEAREST).save(p)
            files.append(str(p))
        subprocess.run(["gifski", "-q", "--fps", str(c["fps"]), "-o", str(out / f"{char}-{name}.gif")] + files,
                       check=True, capture_output=True)
        print(name, len(frames), "frames")


if __name__ == "__main__":
    main()
