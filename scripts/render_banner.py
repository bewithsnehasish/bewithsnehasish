"""Build the dark and light profile banner SVGs.

Usage: python scripts/render_banner.py
Fonts are embedded as base64 so the SVG renders the same everywhere.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

NAME = "Snehasish Mandal"
TAG = "FULL-STACK DEVELOPER / OPTMYZR"
PLACE = "HYDERABAD, IN"
BYE = "Thanks for stopping by"
BYE_TAG = "BUILT IN HYDERABAD, IN"

THEMES = {
    "dark": dict(
        g0="#11111b", g1="#181825", accent="#89b4fa", accent2="#cba6f7",
        glow="#58a6ff", text="#e6ebfa", dim="#7f849c", border="#2b3048",
    ),
    "light": dict(
        g0="#f2f4ff", g1="#e4e8fb", accent="#1e66f5", accent2="#8839ef",
        glow="#1e66f5", text="#2a2c48", dim="#737a91", border="#c9cff0",
    ),
}


def font_face(family: str, file: str, weight: int) -> str:
    data = base64.b64encode((FONTS / file).read_bytes()).decode()
    return (
        "@font-face{font-family:'%s';font-style:normal;font-weight:%d;"
        "src:url(data:font/woff2;base64,%s) format('woff2');}" % (family, weight, data)
    )


def render(theme: dict) -> str:
    faces = "\n".join([
        font_face("Doto", "doto.woff2", 700),
        font_face("Space Mono", "spacemono-400.woff2", 400),
        font_face("Space Mono", "spacemono-700.woff2", 700),
    ])
    t = theme
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 200" width="100%" role="img" aria-label="{NAME} - Full-Stack Developer">
<defs>
<style>{faces}</style>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{t['g0']}"/>
<stop offset="0.55" stop-color="{t['g1']}"/>
<stop offset="1" stop-color="{t['accent']}">
<animate attributeName="stop-color" values="{t['accent']};{t['accent2']};{t['accent']}" dur="16s" repeatCount="indefinite"/>
</stop>
</linearGradient>
<radialGradient id="glow" cx="0.88" cy="0.95" r="0.6">
<stop offset="0" stop-color="{t['glow']}" stop-opacity="0.38"/>
<stop offset="0.55" stop-color="{t['glow']}" stop-opacity="0.07"/>
<stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="860" height="200" rx="16" fill="url(#bg)"/>
<rect width="860" height="200" rx="16" fill="url(#glow)"/>
<rect x="0.5" y="0.5" width="859" height="199" rx="15.5" fill="none" stroke="{t['border']}" stroke-width="1"/>
<text x="40" y="44" font-family="'Space Mono',monospace" font-weight="700" font-size="11" letter-spacing="3.2" fill="{t['accent']}">PROFILE</text>
<text x="820" y="44" font-family="'Space Mono',monospace" font-weight="400" font-size="10" letter-spacing="2.4" fill="{t['dim']}" text-anchor="end">{PLACE}</text>
<text x="38" y="126" font-family="'Doto',monospace" font-weight="700" font-size="76" letter-spacing="1" fill="{t['text']}">{NAME}</text>
<text x="41" y="166" font-family="'Space Mono',monospace" font-weight="400" font-size="12" letter-spacing="2.6" fill="{t['dim']}">{TAG}</text>
</svg>
'''


def render_footer(theme: dict) -> str:
    faces = "\n".join([
        font_face("Doto", "doto.woff2", 700),
        font_face("Space Mono", "spacemono-400.woff2", 400),
    ])
    t = theme
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 140" width="100%" role="img" aria-label="{BYE}">
<defs>
<style>{faces}</style>
<linearGradient id="bg" x1="1" y1="1" x2="0" y2="0">
<stop offset="0" stop-color="{t['g0']}"/>
<stop offset="0.55" stop-color="{t['g1']}"/>
<stop offset="1" stop-color="{t['accent']}">
<animate attributeName="stop-color" values="{t['accent']};{t['accent2']};{t['accent']}" dur="16s" repeatCount="indefinite"/>
</stop>
</linearGradient>
<radialGradient id="glow" cx="0.12" cy="0.65" r="0.6">
<stop offset="0" stop-color="{t['glow']}" stop-opacity="0.34"/>
<stop offset="0.55" stop-color="{t['glow']}" stop-opacity="0.06"/>
<stop offset="1" stop-color="{t['glow']}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="860" height="140" rx="16" fill="url(#bg)"/>
<rect width="860" height="140" rx="16" fill="url(#glow)">
<animate attributeName="opacity" values="0.85;1;0.85" dur="6s" repeatCount="indefinite"/>
</rect>
<rect x="0.5" y="0.5" width="859" height="139" rx="15.5" fill="none" stroke="{t['border']}" stroke-width="1"/>
<text x="48" y="82" font-family="'Doto',monospace" font-weight="700" font-size="38" fill="{t['text']}">{BYE}</text>
<text x="48" y="112" font-family="'Space Mono',monospace" font-weight="400" font-size="11" letter-spacing="2.2" fill="{t['dim']}">{BYE_TAG}</text>
</svg>
'''


def main() -> None:
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        for kind, fn in (("banner", render), ("footer", render_footer)):
            path = out / f"{kind}-{name}.svg"
            path.write_text(fn(theme), encoding="utf-8")
            print("wrote", path.relative_to(ROOT), f"({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

