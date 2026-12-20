"""Animated logo ring for the left side of the profile card.

One logo at a time fades and scales in, then hands over to the next, on a
loop. Plain SMIL animation, so it also moves inside an <img> on GitHub.
"""
from stack_icons import ICONS

SEQ = ["archlinux", "windows", "linux", "typescript", "javascript", "react",
       "nextjs", "tailwind", "nodejs", "csharp", "dotnet", "python", "java",
       "git", "github"]
SLOT = 3.0  # seconds each logo stays in the spotlight
FADE = 0.7  # seconds of cross-fade at each end of a slot

THEMES = {
    "dark": dict(ring="#313244", arc="#89b4fa", halo="#89b4fa", ink="#cdd6f4"),
    "light": dict(ring="#dce0f5", arc="#1e66f5", halo="#1e66f5", ink="#4c4f69"),
}


def too_dark(fill: str) -> bool:
    """True for brand colours that would disappear on the dark card."""
    fill = fill.lstrip("#")
    if len(fill) == 3:
        fill = "".join(c * 2 for c in fill)
    r, g, b = (int(fill[i:i + 2], 16) for i in (0, 2, 4))
    return max(r, g, b) < 70


def logo_block(theme_name: str, cx: float, cy: float, size: float = 260) -> str:
    theme = THEMES[theme_name]
    total = len(SEQ) * SLOT
    fade = FADE / total
    hold_in = (SLOT - FADE) / total
    hold_out = SLOT / total
    icon = size * 0.46

    out = [f'<g transform="translate({cx:.1f} {cy:.1f})">']
    # Dotted orbit, a rotating arc and a soft halo behind the logo.
    out.append(
        f'<circle r="{size * 0.43:.1f}" fill="none" stroke="{theme["ring"]}" '
        f'stroke-width="1.2" stroke-dasharray="1 6" stroke-linecap="round"/>'
    )
    out.append(
        f'<circle r="{size * 0.365:.1f}" fill="none" stroke="{theme["arc"]}" stroke-width="2" '
        f'stroke-dasharray="{size * 0.55:.1f} {size * 2:.1f}" stroke-linecap="round">'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" '
        f'dur="16s" repeatCount="indefinite"/></circle>'
    )
    out.append(
        f'<circle r="{size * 0.27:.1f}" fill="{theme["halo"]}" opacity="0.09"/>'
    )

    for i, name in enumerate(SEQ):
        vb, paths = ICONS[name]
        scale = icon / vb
        begin = i * SLOT
        out.append('<g opacity="0">')
        out.append(
            f'<animate attributeName="opacity" values="0;1;1;0;0" '
            f'keyTimes="0;{fade:.4f};{hold_in:.4f};{hold_out:.4f};1" '
            f'dur="{total}s" begin="{begin}s" repeatCount="indefinite"/>'
        )
        out.append("<g>")
        out.append(
            f'<animateTransform attributeName="transform" type="scale" '
            f'values="0.9;1;1;0.9" keyTimes="0;0.05;0.95;1" '
            f'dur="{total}s" begin="{begin}s" repeatCount="indefinite"/>'
        )
        out.append(f'<g transform="translate({-icon / 2:.1f} {-icon / 2:.1f}) scale({scale:.4f})">')
        for fill, d in paths:
            # Near-black brand colours would vanish on the dark card.
            if theme_name == "dark" and too_dark(fill):
                fill = theme["ink"]
            out.append(f'<path fill="{fill}" d="{d}"/>')
        out.append("</g></g></g>")

    out.append("</g>")
    return "".join(out)
