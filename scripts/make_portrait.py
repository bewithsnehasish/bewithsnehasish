"""Convert a portrait photo into the ASCII art used by the profile card.

Usage: python scripts/make_portrait.py [--cols 70] [--box x0 y0 x1 y1] [--gamma 1.0]
Requires Pillow (pip install pillow); the GitHub Action only reads the result.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "avatar.jpg"
OUT = ROOT / "assets" / "portrait.txt"

# Light to dark; a cell's brightness picks the character.
RAMP = " .:-=+*#%@"
CELL_ASPECT = 0.5
WHITE_CUTOFF = 215  # background brighter than this becomes blank


def convert(cols: int, box: tuple[int, int, int, int], gamma: float) -> list[str]:
    im = Image.open(SRC).convert("L")
    im = im.crop(box)
    im = im.filter(ImageFilter.GaussianBlur(1))
    w, h = im.size
    rows = max(1, round(cols * h / w * CELL_ASPECT))
    im = im.resize((cols, rows), Image.LANCZOS)
    px = list(im.getdata())
    top = len(RAMP) - 1
    lines = []
    for r in range(rows):
        row = px[r * cols:(r + 1) * cols]
        lines.append("".join(
            " " if v > WHITE_CUTOFF else RAMP[min(top, int(((255 - v) / 255) ** gamma * top + 0.5))]
            for v in row
        ).rstrip())
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cols", type=int, default=68)
    ap.add_argument("--box", type=int, nargs=4, default=[70, 10, 400, 460])
    ap.add_argument("--gamma", type=float, default=1.0)
    args = ap.parse_args()
    lines = convert(args.cols, tuple(args.box), args.gamma)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} rows x {max(map(len, lines))} cols -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
