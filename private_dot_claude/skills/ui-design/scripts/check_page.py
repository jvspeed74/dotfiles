"""Static checks on a built page (any OS; replaces shell one-liners).

Usage: uv run --no-project python check_page.py PAGE.html
Pass: both counts are 0.
  raw colours   hex colours outside <style id="theme"> (every colour must come from a theme token)
  hyphen minus  a hyphen-minus before a digit in visible text (every minus must be U+2212)
"""

import re
import sys
from pathlib import Path


def main(args: list[str]) -> int:
    if len(args) != 1 or not Path(args[0]).is_file():
        print(__doc__.strip(), file=sys.stderr)
        return 2
    html = Path(args[0]).read_text(encoding="utf-8")
    if '<style id="theme">' not in html:
        print('error: no <style id="theme"> block; paste theme.css into one', file=sys.stderr)
        return 2
    outside_theme = re.sub(r'(?s)<style id="theme">.*?</style>', "", html)
    raw = re.findall(r"#[0-9a-fA-F]{3,6}\b", outside_theme)
    visible = re.sub(r"(?s)<(script|style)\b.*?</\1>", "", html)
    visible = re.sub(r"<[^>]+>", " ", visible)
    hyphens = re.findall(r"(?:^|[\s(\[])-\d", visible)
    print(f"raw colours outside theme: {len(raw)}")
    print(f"hyphen minus before a digit: {len(hyphens)}")
    return 0 if not raw and not hyphens else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
