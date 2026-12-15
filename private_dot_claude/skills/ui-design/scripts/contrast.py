"""WCAG 2.2 contrast ratio of colour pairs.

Usage: uv run --no-project python contrast.py FOREGROUND BACKGROUND [FOREGROUND BACKGROUND ...]
Colours are 6-digit hex, e.g. "#52514e" "#fcfcfb". Text needs >= 4.5:1; data marks need >= 3:1.
"""

import re
import sys

HEX = re.compile(r"^#?[0-9a-fA-F]{6}$")


def luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    channels = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def ratio(a: str, b: str) -> float:
    x, y = luminance(a), luminance(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def main(args: list[str]) -> int:
    if not args or len(args) % 2:
        print(__doc__.strip(), file=sys.stderr)
        print(f"error: expected pairs of colours, got {len(args)} argument(s)", file=sys.stderr)
        return 2
    bad = [a for a in args if not HEX.match(a)]
    if bad:
        print(f"error: not a 6-digit hex colour: {', '.join(bad)}", file=sys.stderr)
        return 2
    for fg, bg in zip(args[::2], args[1::2], strict=True):
        print(f"{fg} on {bg}: {ratio(fg, bg):.2f}:1")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
