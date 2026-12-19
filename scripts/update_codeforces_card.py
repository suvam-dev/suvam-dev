#!/usr/bin/env python3
"""Generate animated dark & light Obsidian/Porcelain Codeforces card SVGs matching the README Bento grid."""
import html
import json
import os
import urllib.request

HANDLE = os.environ.get("CF_HANDLE", "SUVAM1061")

THEMES = {
    "assets/codeforces-card.svg": {
        "bg": "#0B0D10",
        "border": "#21262D",
        "title": "#E6EDF3",
        "muted": "#8B949E",
        "accent": "#38BDF8",
    },
    "assets/codeforces-card-light.svg": {
        "bg": "#FFFFFF",
        "border": "#D0D7DE",
        "title": "#1F2328",
        "muted": "#656D76",
        "accent": "#0284C7",
    },
}


def cf_get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_svg(handle: str, rank: str, max_rank: str, rows: list[tuple[str, str]], t: dict[str, str]) -> str:
    safe_handle = html.escape(handle)
    safe_sub = html.escape(f"{rank} (max: {max_rank})")
    row_svg = []
    start_y = 74
    step = 24
    for i, (label, val) in enumerate(rows):
        y = start_y + i * step
        delay = f"{0.18 + i * 0.08:.2f}s"
        row_svg.append(
            f'  <g class="row" style="animation-delay:{delay}">\n'
            f'    <text x="20" y="{y}" class="label">{html.escape(label)}</text>\n'
            f'    <text x="235" y="{y}" class="val" text-anchor="end">{html.escape(val)}</text>\n'
            f'  </g>'
        )
    rows_block = "\n".join(row_svg)
    return f"""<svg width="255" height="195" viewBox="0 0 255 195" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{safe_handle} Codeforces Stats">
  <style>
    .title {{ font: 600 16px 'Segoe UI', Ubuntu, Sans-Serif; fill: {t["title"]}; opacity: 0; animation: fadeIn 0.5s ease-out forwards; }}
    .sub {{ font: 400 11.5px 'Segoe UI', Ubuntu, Sans-Serif; fill: {t["muted"]}; opacity: 0; animation: fadeIn 0.5s ease-out 0.1s forwards; }}
    .label {{ font: 400 12.5px 'Segoe UI', Ubuntu, Sans-Serif; fill: {t["muted"]}; }}
    .val {{ font: 600 12.5px 'Segoe UI', Ubuntu, Sans-Serif; fill: {t["title"]}; font-variant-numeric: tabular-nums; }}
    .row {{ opacity: 0; animation: fadeInUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    .bar {{ transform-box: fill-box; transform-origin: bottom center; animation: barPulse 2.8s ease-in-out infinite; }}
    .b1 {{ animation-delay: 0s; }}
    .b2 {{ animation-delay: 0.35s; }}
    .b3 {{ animation-delay: 0.7s; }}
    @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes fadeInUp {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes barPulse {{ 0%, 100% {{ transform: scaleY(1); }} 50% {{ transform: scaleY(0.72); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .title, .sub, .row {{ opacity: 1; animation: none; }}
      .bar {{ animation: none; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="254" height="194" rx="6" ry="6" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1" />
  <g transform="translate(20, 17)" fill="{t["accent"]}">
    <rect class="bar b1" x="0" y="6" width="3.5" height="10" rx="1" opacity="0.65" />
    <rect class="bar b2" x="5.5" y="1" width="3.5" height="15" rx="1" />
    <rect class="bar b3" x="11" y="9" width="3.5" height="7" rx="1" opacity="0.85" />
  </g>
  <text x="42" y="31" class="title">{safe_handle}</text>
  <text x="20" y="49" class="sub">{safe_sub}</text>
{rows_block}
</svg>
"""


def main() -> None:
    info = cf_get(f"https://codeforces.com/api/user.info?handles={HANDLE}")["result"][0]
    rating_hist = cf_get(f"https://codeforces.com/api/user.rating?handle={HANDLE}")["result"]
    status = cf_get(f"https://codeforces.com/api/user.status?handle={HANDLE}")["result"]
    solved = {
        (s["problem"].get("contestId"), s["problem"].get("index"))
        for s in status
        if s.get("verdict") == "OK"
    }
    rows = [
        ("Contest Rating", str(info.get("rating", 0))),
        ("Max Rating", str(info.get("maxRating", 0))),
        ("Rated Contests", str(len(rating_hist))),
        ("Problems Solved", str(len(solved))),
        ("Submissions", str(len(status))),
    ]
    for path, palette in THEMES.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(build_svg(info["handle"], info.get("rank", "unrated").title(), info.get("maxRank", "unrated").title(), rows, palette))


if __name__ == "__main__":
    main()
