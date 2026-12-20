"""Render the profile card SVGs (dark + light) for the README.

Stats (repos, commits, stars, followers) and uptime are read from GitHub at
render time; the GitHub Action runs this daily.

Usage: python scripts/render_card.py [--offline]
"""
import argparse
import json
import os
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
LOGIN = "bewithsnehasish"
JOINED = date(2023, 5, 15)

WIDTH = 62  # columns of info text on the right
PAD = 28
GAP = 28
ASCII_FONT, ASCII_CHAR_W, ASCII_LINE = 9, 5.4, 10.4
INFO_FONT, INFO_CHAR_W, INFO_LINE = 14, 8.4, 18.5
PAL_W, PAL_H, PAL_TOP = 24, 14, 12
STAT_SPLIT = 36

# Digits 0-9 in portrait.txt pick a character; 0 is always blank background.
# Light mode reverses the ink so the face stays readable on a pale card.
RAMPS = {
    "dark": " .:-=+*#%@",
    "light": " @%#*+=-:.",
}

# Rows of the info panel. Strings are keys, None marks a section rule,
# blank entries disappear, "{...}" placeholders are filled in later.
PROFILE = [
    ("snehasish@bewithsnehasish", None),  # header rule
    ("OS", "Arch Linux, Windows 11"),
    ("Role", "Full-Stack Developer"),
    ("Uptime", "{uptime}"),
    ("Location", "Hyderabad, India"),
    ("Stack", "React, Next.js, TypeScript, C#/.NET"),
    ("Tools", "Neovim, WezTerm, Docker"),
    ("Languages", "TypeScript, JavaScript, C#, Python, Java"),
    "-",
    ("- Contact", None),
    ("Email", "mandalsneh97@gmail.com"),
    ("LinkedIn", "in/snehasishmandal-dev"),
    ("X", "@bewithsnehasish"),
    "-",
    ("- GitHub Stats", None),
    "{stats_repos}",
    "{stats_commits}",
]

THEMES = {
    "dark": dict(
        bg="#1e1e2e", text="#cdd6f4", key="#cba6f7", value="#89b4fa", dim="#6c7086",
        palette=["#45475a", "#f38ba8", "#a6e3a1", "#f9e2af",
                 "#89b4fa", "#cba6f7", "#94e2d5", "#bac2de"],
    ),
    "light": dict(
        bg="#eff1f5", text="#4c4f69", key="#8839ef", value="#1e66f5", dim="#9ca0b0",
        palette=["#5c5f77", "#d20f39", "#40a02b", "#df8e1d",
                 "#1e66f5", "#8839ef", "#179299", "#acb0be"],
    ),
}

STATS_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, first: 100) {
      totalCount
      nodes { stargazerCount }
    }
  }
}
"""

COMMITS_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""


def graphql(token: str, query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.load(resp)
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch_stats(token: str) -> dict:
    user = graphql(token, STATS_QUERY, {"login": LOGIN})["user"]
    now = datetime.now(timezone.utc)
    commits = 0
    for year in range(JOINED.year, now.year + 1):
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        end = min(datetime(year + 1, 1, 1, tzinfo=timezone.utc), now)
        cc = graphql(token, COMMITS_QUERY, {
            "login": LOGIN, "from": start.isoformat(), "to": end.isoformat(),
        })["user"]["contributionsCollection"]
        commits += cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
    return {
        "repos": user["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in user["repositories"]["nodes"]),
        "commits": commits,
        "followers": user["followers"]["totalCount"],
    }


def uptime(today: date) -> str:
    months = (today.year - JOINED.year) * 12 + today.month - JOINED.month
    if today.day < JOINED.day:
        months -= 1
    anchor_month = JOINED.month - 1 + months
    anchor = date(JOINED.year + anchor_month // 12, anchor_month % 12 + 1, JOINED.day)
    days = (today - anchor).days
    years, months = divmod(months, 12)

    def unit(n: int, word: str) -> str:
        return f"{n} {word}{'' if n == 1 else 's'}"

    return f"{unit(years, 'year')}, {unit(months, 'month')}, {unit(days, 'day')}"


def kv(key: str, value: str, width: int) -> list[tuple[str, str]]:
    """". Key: ...... value" padded to exactly `width` characters."""
    head, tail = f"{key}:", f" {value}"
    dots = width - 2 - len(head) - len(tail) - 1
    if dots < 2:
        raise ValueError(f"line too long for {width} cols: {key}: {value}")
    return [("dim", ". "), ("key", key), ("text", ":"), ("dim", " " + "." * dots), ("value", tail)]


def rule(title: str, width: int) -> list[tuple[str, str]]:
    return [("text", title + " "), ("dim", "-" * (width - len(title) - 1))]


def stat_pair(left: tuple[str, str], right: tuple[str, str]) -> list[tuple[str, str]]:
    right_width = WIDTH - STAT_SPLIT - 3 + 2
    return kv(*left, STAT_SPLIT) + [("text", " | ")] + kv(*right, right_width)[1:]


def info_lines(stats: dict, today: date) -> list[list[tuple[str, str]]]:
    lines: list[list[tuple[str, str]]] = []
    for row in PROFILE:
        if isinstance(row, str):
            if row == "-":
                lines.append([("dim", ".")])
            elif row == "{stats_repos}":
                lines.append(stat_pair(("Repos", f"{stats['repos']:,}"),
                                       ("Stars", f"{stats['stars']:,}")))
            elif row == "{stats_commits}":
                lines.append(stat_pair(("Commits", f"{stats['commits']:,}"),
                                       ("Followers", f"{stats['followers']:,}")))
            continue
        key, value = row
        if value is None:
            lines.append(rule(key, WIDTH))
        else:
            lines.append(kv(key, value.format(uptime=uptime(today)), WIDTH))
    return lines


def portrait_lines(digits: list[str], theme: str) -> list[str]:
    ramp = RAMPS[theme]
    return ["".join(ramp[int(d)] for d in line) for line in digits]


def render(theme: dict, portrait: list[str], info: list[list[tuple[str, str]]]) -> str:
    ascii_cols = max(len(line) for line in portrait)
    ascii_w = ascii_cols * ASCII_CHAR_W
    ascii_h = len(portrait) * ASCII_LINE
    info_w = WIDTH * INFO_CHAR_W
    info_h = len(info) * INFO_LINE
    palette_h = PAL_TOP + PAL_H
    content_h = max(ascii_h, info_h + palette_h)
    width = round(PAD * 2 + ascii_w + GAP + info_w)
    height = round(PAD * 2 + content_h)

    colours = {k: theme[k] for k in ("text", "key", "value", "dim")}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Consolas, \'DejaVu Sans Mono\', \'Courier New\', monospace">',
        "<style>text { white-space: pre; }</style>",
        f'<rect width="{width}" height="{height}" rx="15" fill="{theme["bg"]}"/>',
    ]

    # Left column: the ASCII portrait, centred vertically.
    y0 = PAD + (content_h - ascii_h) / 2 + ASCII_LINE * 0.8
    out.append(f'<g fill="{theme["text"]}" font-size="{ASCII_FONT}">')
    for i, line in enumerate(portrait):
        line = line.ljust(ascii_cols)
        out.append(
            f'<text x="{PAD}" y="{y0 + i * ASCII_LINE:.1f}" textLength="{ascii_w:.1f}" '
            f'lengthAdjust="spacing">{escape(line)}</text>'
        )
    out.append("</g>")

    # Right column: key/value lines with dotted leaders.
    x = PAD + ascii_w + GAP
    y1 = PAD + (content_h - (info_h + palette_h)) / 2 + INFO_LINE * 0.8
    out.append(f'<g font-size="{INFO_FONT}">')
    for i, spans in enumerate(info):
        n = sum(len(text) for _, text in spans)
        tspans = "".join(f'<tspan fill="{colours[kind]}">{escape(text)}</tspan>' for kind, text in spans)
        out.append(
            f'<text x="{x:.1f}" y="{y1 + i * INFO_LINE:.1f}" textLength="{n * INFO_CHAR_W:.1f}" '
            f'lengthAdjust="spacing">{tspans}</text>'
        )
    out.append("</g>")

    # neofetch-style colour blocks under the info.
    py = y1 + len(info) * INFO_LINE + PAL_TOP - PAL_H
    out.append("<g>")
    for c in range(8):
        bx = x + 2 * INFO_CHAR_W + c * (PAL_W + 0)
        out.append(f'<rect x="{bx:.1f}" y="{py:.1f}" width="{PAL_W}" height="{PAL_H}" fill="{theme["palette"][c]}"/>')
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use placeholder stats")
    args = ap.parse_args()

    if args.offline:
        stats = dict(repos=58, stars=3, commits=1499, followers=18)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        stats = fetch_stats(token)
    print("stats:", stats)

    digits = (ROOT / "assets" / "portrait.txt").read_text(encoding="utf-8").splitlines()
    info = info_lines(stats, date.today())
    for name, theme in THEMES.items():
        path = ROOT / "assets" / f"card-{name}.svg"
        path.write_text(render(theme, portrait_lines(digits, name), info), encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
