"""Zoomed review image with a pixel grid and coordinates, for hand passes.

Run: uv run python pipeline/sketch/gridview.py <in.png> <out.png> [x0 y0 x1 y1] [scale]
"""
import sys

from PIL import Image, ImageDraw


def main():
    src, dst = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert("RGBA")
    if len(sys.argv) >= 7:
        x0, y0, x1, y1 = map(int, sys.argv[3:7])
    else:
        x0, y0, x1, y1 = 0, 0, im.width, im.height
    s = int(sys.argv[7]) if len(sys.argv) >= 8 else 14
    crop = im.crop((x0, y0, x1, y1))
    pad = 22
    out = Image.new("RGBA", (crop.width * s + pad, crop.height * s + pad), (250, 247, 240, 255))
    bg = Image.new("RGBA", (crop.width * s, crop.height * s), (255, 255, 255, 255))
    bg.alpha_composite(crop.resize((crop.width * s, crop.height * s), Image.NEAREST))
    out.alpha_composite(bg, (pad, pad))
    d = ImageDraw.Draw(out)
    for i in range(crop.width + 1):
        x = pad + i * s
        d.line([(x, pad), (x, out.height)], fill=(0, 0, 0, 40) if (x0 + i) % 4 else (255, 0, 0, 110))
        if i < crop.width and (x0 + i) % 2 == 0:
            d.text((x + 2, 4), str(x0 + i), fill=(120, 0, 0, 255))
    for j in range(crop.height + 1):
        y = pad + j * s
        d.line([(pad, y), (out.width, y)], fill=(0, 0, 0, 40) if (y0 + j) % 4 else (255, 0, 0, 110))
        if j < crop.height:
            d.text((2, y + 2), str(y0 + j), fill=(120, 0, 0, 255))
    out.save(dst)


if __name__ == "__main__":
    main()
