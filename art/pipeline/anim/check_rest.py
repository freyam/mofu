"""Check: the rig at rest must match the approved stand (r2-moss-stand.png)."""
import sys
from pathlib import Path

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).parent))
import mossrig as mr  # noqa: E402
from palette import GOLDEN, RED  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
im = mr.render(mr.Pose(), GOLDEN, RED)
w, h, fx, fy = mr.FRAMES["moss"]
crop = im.crop((fx, fy, fx + 64, fy + 52))
ref = Image.open(Path(__file__).parent / "ref" / "r2-moss-stand.png").convert("RGBA")
diff = ImageChops.difference(crop, ref)
print("frame bbox", im.getbbox(), "diff bbox", diff.getbbox(), "outside", im.crop((0, 0, w, fy)).getbbox())
pup = mr.render(mr.Pose(), GOLDEN, RED, mr.PUP)
print("pup bbox", pup.getbbox(), pup.size)
ref_pup = Image.open(Path(__file__).parent / "ref" / "r3-pup.png").convert("RGBA")
print("pup ref bbox", ref_pup.getbbox())
if len(sys.argv) > 1:
    out = Path(sys.argv[1])
    sheet = Image.new("RGBA", (w + 60, h), (251, 241, 226, 255))
    sheet.alpha_composite(im, (0, 0))
    sheet.alpha_composite(pup, (w + 2, h - pup.height))
    sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save(out / "rest.png")
