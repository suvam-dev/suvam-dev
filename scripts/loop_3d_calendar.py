#!/usr/bin/env python3
"""Convert one-shot 3D bar growth animations into a calm looping rise-hold-lower cycle.

Keeps pie/text opacity animations one-shot so labels stay readable at all times.
"""
import os
import re

TARGETS = [
    "profile-3d-contrib/profile-customize.svg",
    "profile-3d-contrib/profile-customize-light.svg",
]

# Match animateTransform (translate) and animate (height) on 3D bars
BAR_ANIM_RE = re.compile(
    r'(<(?:animateTransform|animate)[^>]*?'
    r'attributeName="(?:transform|height)"[^>]*?'
    r'values="([^";]+);([^";]+)"[^>]*?)'
    r'dur="3s"\s+repeatCount="1"'
)


def convert_svg(svg: str) -> tuple[str, int]:
    def repl(match: re.Match) -> str:
        prefix, start_v, end_v = match.group(1), match.group(2), match.group(3)
        new_prefix = prefix.replace(
            f'values="{start_v};{end_v}"',
            f'values="{start_v};{end_v};{end_v};{start_v}"',
        )
        return (
            f'{new_prefix}'
            f'keyTimes="0;0.28;0.82;1" '
            f'calcMode="spline" '
            f'keySplines="0.22 1 0.36 1;0 0 1 1;0.64 0 0.78 0" '
            f'dur="9s" repeatCount="indefinite"'
        )

    return BAR_ANIM_RE.subn(repl, svg)


def main() -> None:
    for path in TARGETS:
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        updated, count = convert_svg(raw)
        with open(path, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"Looped {count} bar animations in {path}")


if __name__ == "__main__":
    main()
