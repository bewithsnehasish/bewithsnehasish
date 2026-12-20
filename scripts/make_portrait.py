"""Turn the profile photo into the ASCII grid used by the profile card.

Usage: python scripts/make_portrait.py
Writes assets/portrait.txt, one digit (0-9) per cell: 0 is background and
1-9 are brightness steps. render_card.py maps the digits to characters.
Requires Pillow and numpy (the GitHub Action only reads the result).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "avatar.jpg"
OUT = ROOT / "assets" / "portrait.txt"

# Head and shoulders crop of the 640x640 photo.
CROP = (212, 98, 462, 432)
POLY = [
    (256, 640), (254, 330), (250, 268), (258, 200), (282, 150), (322, 120),
    (358, 111), (392, 131), (424, 168), (443, 214), (444, 258), (428, 285),
    (426, 320), (408, 342), (398, 380), (386, 404), (410, 418), (436, 442),
    (456, 476), (476, 526), (492, 584), (506, 640), (0, 640), (0, 514),
    (24, 499), (60, 476), (110, 448), (160, 426), (205, 409), (240, 396),
    (262, 382), (240, 332), (242, 290), (250, 262),
]
COLS = 72
CELL_ASPECT = 0.52  # matches the 5.4 x 10.4 px characters in the card
LO, HI, GAMMA = 0.06, 0.92, 0.75
SHARPEN_AMOUNT, SHARPEN_SIGMA = 1.2, 0.7
CURVE_K = 4.0
BG_CUTOFF = 0.03

# Soft darkening over the two eyes (source pixels) so they stay visible as dots.
EYES = [(290, 260), (370, 266)]
EYE_SIGMA_COLS, EYE_SIGMA_ROWS = 4.4, 1.7
EYE_BURN = 0.38


def gaussian_blur(a: np.ndarray, sigma: float) -> np.ndarray:
    radius = max(1, int(round(sigma * 3)))
    xs = np.arange(-radius, radius + 1, dtype=np.float32)
    k = np.exp(-(xs ** 2) / (2 * sigma ** 2))
    k /= k.sum()
    pad = np.pad(a, radius, mode="edge")
    tmp = sum(k[i] * pad[:, i:i + a.shape[1]] for i in range(len(k)))
    return sum(k[i] * tmp[i:i + a.shape[0], :] for i in range(len(k)))


def cutout(im: Image.Image) -> Image.Image:
    """Keep only the person (polygon around hair, face and shirt) over black."""
    w, h = im.size
    scale = 4
    mask = Image.new("L", (w * scale, h * scale), 0)
    ImageDraw.Draw(mask).polygon([(x * scale, y * scale) for x, y in POLY], fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    alpha = np.asarray(mask, dtype=np.float32) / 255.0
    rgb = np.asarray(im, dtype=np.float32) * alpha[:, :, None]
    return Image.fromarray(rgb.astype(np.uint8), "RGB")


def convert(im: Image.Image, cols: int = COLS) -> list[str]:
    lum_im = cutout(im).convert("L").crop(CROP)
    w, h = lum_im.size
    rows = max(1, round(cols * h / w * CELL_ASPECT))
    grid = np.asarray(lum_im.resize((cols, rows), Image.BOX), dtype=np.float32) / 255.0
    bg = grid < BG_CUTOFF

    # Levels, then sharpen on the small grid to bring out eyes, brows and smile.
    g = np.clip((grid - LO) / (HI - LO), 0, 1) ** GAMMA
    g = np.clip(g + SHARPEN_AMOUNT * (g - gaussian_blur(g, SHARPEN_SIGMA)), 0, 1)

    # Contrast S-curve around mid grey, stretched back to 0-1.
    s = 1.0 / (1.0 + np.exp(-CURVE_K * (g - 0.5)))
    s = (s - s.min()) / (s.max() - s.min())
    x0, y0, x1, y1 = CROP
    rr, cc = np.mgrid[0:rows, 0:cols]
    for ex, ey in EYES:
        ec = (ex - x0) / (x1 - x0) * cols
        er = (ey - y0) / (y1 - y0) * rows
        s *= 1.0 - EYE_BURN * np.exp(-0.5 * (((cc - ec) / EYE_SIGMA_COLS) ** 2
                                            + ((rr - er) / EYE_SIGMA_ROWS) ** 2))
    s[bg] = 0.0
    digits = np.clip(np.rint(s * 9), 0, 9).astype(int)
    return ["".join(str(d) for d in row) for row in digits]


def main() -> None:
    im = Image.open(SRC).convert("RGB")
    if im.size != (640, 640):
        im = im.resize((640, 640), Image.LANCZOS)
    lines = convert(im)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} rows x {len(lines[0])} cols -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
