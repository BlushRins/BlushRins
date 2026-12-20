"""Typeset the profile banners and pack Blender poses into a seamless 8-second loop."""
import argparse
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get("PROFILE_FONT_ROOT", "/usr/share/fonts"))
CREAM, ROSE, MINT = "#fff1dd", "#ffb2c7", "#abe7c3"


def night(size, center, spread):
    w, h = size
    y, x = np.ogrid[:h, :w]
    glow = np.exp(-((x - center[0]) ** 2 + (y - center[1]) ** 2) / spread ** 2)
    noise = np.random.default_rng(44).normal(0, 1.4, (h, w))
    rgb = np.dstack([base + glow * tint + noise for base, tint in
                     [(35, 64), (28, 26), (47, 32)]])
    return Image.fromarray(rgb.astype("uint8"))


def font(kind, size):
    path, face = {
        "sans": ("inter/Inter.ttc", 10),
        "display": ("inter/Inter.ttc", 32),
        "italic": ("noto/NotoSerifDisplay-MediumItalic.ttf", 0),
        "mono": ("noto/NotoSansMono-Regular.ttf", 0),
    }[kind]
    return ImageFont.truetype(FONTS / path, size, index=face)


def lettering(bg, mobile):
    draw = ImageDraw.Draw(bg)
    x = 99 if not mobile else 68
    baseline = 369 if not mobile else 817
    draw.text((470 if mobile else x, baseline - 183), "Hi, I’m Matthew Llenos",
              font=font("sans", 43), anchor="ms" if mobile else "ls", fill=CREAM)
    draw.text((x - 11, baseline), "Blush", font=font("display", 168), anchor="ls", fill=CREAM)
    draw.text((x + 427, baseline), "Rins", font=font("italic", 180), anchor="ls", fill=ROSE)
    role = x + 71 if mobile else x
    draw.text((role + 2, baseline + 91), ">_", font=font("mono", 38), anchor="ls", fill=MINT)
    draw.text((role + 66, baseline + 91), "Aspiring software developer", font=font("mono", 37),
              anchor="ls", fill="#ead9e6")


def sparkle(image, x, y, rad, color):
    # Four cusps on a concave curve, drawn oversize for soft, clean edges.
    r = round(rad * 3)
    tile = Image.new("RGBA", (2 * r + 2, 2 * r + 2))
    angles = [i * math.pi / 32 for i in range(64)]
    pts = [(r + r * .84 * math.cos(t) ** 3, r + r * math.sin(t) ** 3) for t in angles]
    ImageDraw.Draw(tile).polygon(pts, color)
    tile = tile.resize((2 * round(rad),) * 2, Image.Resampling.LANCZOS)
    image.paste(tile, (x - tile.width // 2, y - tile.height // 2), tile)


def layout(mobile):
    if mobile:
        size, center, side = (940, 990), (470, 281), 610
        stars = [(180, 154, 30, ROSE), (745, 101, 22, CREAM), (779, 135, 10, MINT)]
    else:
        size, center, side = (1600, 630), (1237, 308), 674
        stars = [(958, 193, 24, CREAM), (1491, 110, 29, ROSE), (1523, 147, 12, MINT)]
    bg = night(size, (center[0] + 66, center[1] - 45), 485)
    lettering(bg, mobile)
    for star in stars:
        sparkle(bg, *star)
    mask = Image.new("L", (size[0] * 2, size[1] * 2))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), 64, fill=255)
    bg.putalpha(mask.resize(size, Image.Resampling.LANCZOS))
    return bg, (center[0] - side // 2, center[1] - side // 2), side


def feather(image):
    # Attenuate just the shadow catcher at the boundary of the square render.
    side = image.width
    x = np.linspace(0, 1, side)
    ramp = np.clip(np.minimum(x, 1 - x) / .105, 0, 1)
    ramp = ramp ** 2 * (3 - 2 * ramp)
    alpha = np.asarray(image.getchannel("A"))
    image.putalpha(Image.fromarray((alpha * ramp * ramp[:, None]).astype("uint8")))
    return image


def pose(base, path):
    # Blend the render border into the static shot. Only the sprout, CRT and
    # three keys move. Hold the rest still to avoid noise in the darkest areas.
    patch = Image.open(path).convert("RGBA")
    x, y, r, b = patch.getbbox()
    inset = round(base.width * .013)
    mask = Image.new("L", base.size)
    ImageDraw.Draw(mask).rectangle((x + inset, y + inset, r - inset, b - inset), 255)
    mask = mask.filter(ImageFilter.GaussianBlur(inset / 3))
    return Image.composite(patch, base, mask)


def place(bg, pos, side, original):
    art = original.resize((side, side), Image.Resampling.LANCZOS)
    image = bg.copy()
    image.alpha_composite(art, dest=pos)
    image.putalpha(bg.getchannel("A"))
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--dest", type=Path, default=ROOT / "assets")
    parser.add_argument("--still", action="store_true")
    args = parser.parse_args()
    args.dest.mkdir(parents=True, exist_ok=True)
    base = feather(Image.open(args.directory / "terminal-001.png").convert("RGBA"))
    for mobile, name in [(False, "desk"), (True, "desk-mobile")]:
        template = layout(mobile)
        still = place(*template, base)
        still.save(args.dest / f"{name}-still.webp", quality=96, method=6)
        if args.still:
            continue
        poses = [int(n) for n in (args.directory / "frames.txt").read_text().split()]
        times = [round((n - 1) * 1000 / 24) for n in poses + [193]]
        durations = [b - a for a, b in zip(times, times[1:])]
        frames = (place(*template, pose(base, args.directory / f"terminal-{n:03}.png"))
                  for n in poses[1:])
        still.save(args.dest / f"{name}.webp", save_all=True, append_images=frames,
                   duration=durations, loop=0, quality=94, method=4, kmin=0, kmax=0)


if __name__ == "__main__":
    main()
