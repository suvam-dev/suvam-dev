#!/usr/bin/env python3
"""Generate an Obsidian Monolith Codeforces card SVG matching the README Bento grid."""
import html
import json
import os
import urllib.request

HANDLE = os.environ.get("CF_HANDLE", "SUVAM1061")
OUT_PATH = os.environ.get("OUT_PATH", "assets/codeforces-card.svg")


def cf_get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_svg(handle: str, rank: str, max_rank: str, rows: list[tuple[str, str]]) -> str:
    safe_handle = html.escape(handle)
    safe_sub = html.escape(f"{rank} (max: {max_rank})")
    row_svg = []
    start_y = 74
    step = 24
    for i, (label, val) in enumerate(rows):
        y = start_y + i * step
        row_svg.append(
            f'  <text x="20" y="{y}" class="label">{html.escape(label)}</text>\n'
            f'  <text x="235" y="{y}" class="val" text-anchor="end">{html.escape(val)}</text>'
        )
    rows_block = "\n".join(row_svg)
    return f"""<svg width="255" height="195" viewBox="0 0 255 195" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{safe_handle} Codeforces Stats">
  <style>
    .title {{ font: 600 16px 'Segoe UI', Ubuntu, Sans-Serif; fill: #E6EDF3; }}
    .sub {{ font: 400 11.5px 'Segoe UI', Ubuntu, Sans-Serif; fill: #8B949E; }}
    .label {{ font: 400 12.5px 'Segoe UI', Ubuntu, Sans-Serif; fill: #8B949E; }}
    .val {{ font: 600 12.5px 'Segoe UI', Ubuntu, Sans-Serif; fill: #E6EDF3; font-variant-numeric: tabular-nums; }}
  </style>
  <rect x="0.5" y="0.5" width="254" height="194" rx="6" ry="6" fill="#0B0D10" stroke="#21262D" stroke-width="1" />
  <g transform="translate(20, 17)" fill="#38BDF8">
    <rect x="0" y="6" width="3.5" height="10" rx="1" opacity="0.65" />
    <rect x="5.5" y="1" width="3.5" height="15" rx="1" />
    <rect x="11" y="9" width="3.5" height="7" rx="1" opacity="0.85" />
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
    svg = build_svg(
        handle=info["handle"],
        rank=info.get("rank", "unrated").title(),
        max_rank=info.get("maxRank", "unrated").title(),
        rows=rows,
    )
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
