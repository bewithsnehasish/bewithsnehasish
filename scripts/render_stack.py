"""Render the stack strip (one row of tech logos) as dark and light SVGs.

Usage: python scripts/render_stack.py
The icon paths live in stack_icons.py, so the strip needs no external
image service and both themes are plain files in the repo.
"""
from pathlib import Path

from stack_icons import ICONS

ROOT = Path(__file__).resolve().parent.parent

WIDTH, HEIGHT = 860, 48
ICON, GAP = 30, 20
ROW = ["archlinux", "linux", "react", "nextjs", "typescript", "javascript",
       "tailwind", "nodejs", "dotnet", "csharp", "python", "java", "git",
       "github"]

THEMES = {
    "dark": dict(mono="#cdd6f4"),
    "light": dict(mono="#4c4f69"),
}
LABELS = {
    "archlinux": "Arch Linux", "linux": "Linux",
    "react": "React", "nextjs": "Next.js", "typescript": "TypeScript",
    "javascript": "JavaScript", "tailwind": "Tailwind CSS", "nodejs": "Node.js",
    "dotnet": ".NET", "csharp": "C#", "python": "Python", "java": "Java",
    "git": "Git", "github": "GitHub", "linux": "Linux",
}


def is_black(fill: str) -> bool:
    """True for brand colours that disappear on the dark card."""
    fill = fill.lstrip("#")
    if len(fill) == 3:
        fill = "".join(c * 2 for c in fill)
    r, g, b = (int(fill[i:i + 2], 16) for i in (0, 2, 4))
    return max(r, g, b) < 70


def render(theme: dict) -> str:
    total = len(ROW) * ICON + (len(ROW) - 1) * GAP
    x = (WIDTH - total) / 2
    y = (HEIGHT - ICON) / 2
    label = "Tech stack: " + ", ".join(LABELS[n] for n in ROW)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{label}">',
        f"<title>{label}</title>",
    ]
    for name in ROW:
        vb, paths = ICONS[name]
        scale = ICON / vb
        out.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.4f})">')
        for fill, d in paths:
            # Near-black brand colours are swapped for the theme ink so the
            # logo stays visible on a dark page.
            if theme is THEMES["dark"] and is_black(fill):
                fill = theme["mono"]
            out.append(f'<path fill="{fill}" d="{d}"/>')
        out.append("</g>")
        x += ICON + GAP
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        path = out / f"stack-{name}.svg"
        path.write_text(render(theme), encoding="utf-8")
        print("wrote", path.relative_to(ROOT), f"({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
