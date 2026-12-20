"""Animated ASCII logo ring for the left side of the profile card.

One logo at a time fades in, holds, and hands over to the next on a loop.
Plain SMIL animation, so it also moves inside an <img> on GitHub.
"""
from xml.sax.saxutils import escape

from logo_ascii import ASCII

SEQ = ["archlinux", "windows", "linux", "typescript", "javascript", "react",
       "nextjs", "tailwind", "nodejs", "csharp", "dotnet", "python", "java",
       "git", "github"]
SLOT = 3.0  # seconds each logo stays in the spotlight
FADE = 0.7  # seconds of cross-fade at each end of a slot

CHAR_W, LINE_H, FONT = 5.4, 10.4, 9

THEMES = {
    "dark": dict(ink="#cdd6f4"),
    "light": dict(ink="#4c4f69"),
}


def logo_block(theme_name: str, cx: float, cy: float) -> str:
    theme = THEMES[theme_name]
    total = len(SEQ) * SLOT
    fade = FADE / total
    hold_in = (SLOT - FADE) / total
    hold_out = SLOT / total

    rows = len(ASCII[SEQ[0]])
    cols = max(len(line) for line in ASCII[SEQ[0]])
    art_w, art_h = cols * CHAR_W, rows * LINE_H
    x = cx - art_w / 2
    y0 = cy - art_h / 2 + LINE_H * 0.8

    out = [f'<g fill="{theme["ink"]}" font-size="{FONT}">']
    for i, name in enumerate(SEQ):
        begin = i * SLOT
        out.append('<g opacity="0">')
        out.append(
            f'<animate attributeName="opacity" values="0;1;1;0;0" '
            f'keyTimes="0;{fade:.4f};{hold_in:.4f};{hold_out:.4f};1" '
            f'dur="{total}s" begin="{begin}s" repeatCount="indefinite"/>'
        )
        for r, line in enumerate(ASCII[name]):
            out.append(
                f'<text x="{x:.1f}" y="{y0 + r * LINE_H:.1f}" textLength="{art_w:.1f}" '
                f'lengthAdjust="spacing">{escape(line)}</text>'
            )
        out.append("</g>")
    out.append("</g>")
    return "".join(out)
