# Pages (HTML pages and artifacts)

Read with `SKILL.md`, which holds the tokens, the type scale and the emphasis and symbol vocabulary. Paths are relative to the skill's folder.

Contents: Components · Markup examples · Assembly · Font · Glyph coverage · Checks

## Components

- **Sticky top bar:**
  - 52 px tall: the page name plus section links;
  - the section in view shows in `--accent` with a 2 px underline (`assets/page.js`, NAV);
  - on narrow screens the links scroll sideways, and the name hides at ≤ 820 px.
- **Header:**
  - a scope line in `--ink-2`, 15 px: what the page covers, its data and dates, and the project it belongs to;
  - the finding as the h1;
  - a lede paragraph;
  - stat tiles.
- **Stat tiles:**
  - a `--tile` fill with no border;
  - the number at the section size (22–28 px), weight 800, in ink, or in `--better`/`--worse` when it is a verdict;
  - a 15 px label;
  - a tag: a verdict tag (icon plus word), or a neutral tag giving the size of the effect.
- **Sections:**
  - each heading states its finding;
  - figure and prose in two columns (1.45 : 1), collapsing to one column at ≤ 860 px;
  - a hairline rule between sections.
- **Page figures:**
  - SVG drawn at the element's width (`assets/charts.js`);
  - a direct label for each series where it fits, or else an HTML legend whose swatches match the marks exactly;
  - reference lines in `--muted`, with their name and value;
  - axis titles 15 px/600 in ink; ticks 15 px in `--ink-2`;
  - a caption: "**Figure N.** What is plotted, population, method. Source: (the data file)."
- **Tables:**
  - header on `--tile`, 15 px/600, `--ink-2`;
  - intervals as `[a, b]` with true minus signs;
  - reading cells led by a symbol;
  - class `stack` for the phone layout (`assets/page.js`, STACK).
- **Notes and caveats:** a hazard icon plus 15 px `--ink-2` text (`.caveat`).
- **Next steps:** a `ul.todo` list, with the todo icon and a bold lead phrase on each item.

The theme covers look and components only. It prescribes no required sections.

## Markup examples

For a whole finished page, open `references/setup_report_example.html`; `references/build_page_example.py` shows how it was assembled. Both are for reading, not templates to copy.

```html
<!-- colour key: names a plotted series in prose -->
<span class="key" style="--k:var(--series-1);--kt:var(--series-1-text)"><i class="dot"></i>P3</span>
<span class="key" style="--k:var(--muted);--kt:var(--ink-2)"><i class="band"></i>grey band</span>

<!-- verdict in prose; takeaway; defined term -->
costs <span class="down">0.18 s a lap</span> · gains <span class="up">1.76 km/h</span> · <strong>no change resolves</strong> · the <em>knee</em>

<!-- stat tile with a verdict tag -->
<div class="tile"><b class="down">+3.2&nbsp;s</b><p>Lap-time cost on lap 2</p>
  <span class="tag worse"><svg class="ic ic-alert" aria-hidden="true"><use href="#i-alert"/></svg>Slower</span></div>

<!-- table reading cells -->
<td><span class="up"><svg class="ic ic-check" aria-hidden="true"><use href="#i-check"/></svg>Faster at each step</span></td>
<td><span class="dim"><svg class="ic ic-minus" aria-hidden="true"><use href="#i-minus"/></svg>No signature</span></td>

<!-- caveat note; next-step item -->
<p class="meta caveat"><svg class="ic ic-hazard" aria-hidden="true"><use href="#i-hazard"/></svg><span>Bias changed between paired laps.</span></p>
<ul class="todo"><li><svg class="ic ic-todo" aria-hidden="true"><use href="#i-todo"/></svg><span><strong>Run wing P3:</strong> +1.5–1.8 km/h.</span></li></ul>
```

## Assembly

1. Paste `assets/theme.css` into `<style id="theme">` in `<head>`. The `id` matters: `scripts/check_page.py` relies on it.
2. Add the STACK part of `assets/page.js` in `<head>`.
3. Paste the sprite from `assets/icons.svg` once, at the top of `<body>`.
4. Put the data, `assets/charts.js` (helpers: `frame` draws gridlines, ticks and axis titles; `size` fits the SVG to its width; `gutter` places direct labels without overlap; `mark` draws circle, diamond or square markers, filled or hollow; `fmt` and `sfmt` format numbers with a true minus), the page's own chart functions and the NAV part of `assets/page.js` in the last `<script>` of `<body>`, wrapped in `{ }`.
5. Generate the page with a builder script, so every number comes from a results file and none is typed by hand.

## Font

**A page published as one HTML file must inline the font.** Never use a Google Fonts link: some viewers and previews block it, and the page then renders in a fallback font. Replace the `url(...)` in `theme.css` with base64:

```python
import base64
from pathlib import Path

skill = Path(".claude/skills/ui-design")  # or the value of ${CLAUDE_SKILL_DIR}
font = base64.b64encode((skill / "assets/LibreFranklin-latin-var.woff2").read_bytes()).decode("ascii")
css = (skill / "assets/theme.css").read_text(encoding="utf-8")
css = css.replace("url(LibreFranklin-latin-var.woff2)", f"url(data:font/woff2;base64,{font})")
```

The WOFF2 file is 29 KB: one variable file covering every weight, under the SIL OFL 1.1 licence (`assets/OFL.txt`).

## Glyph coverage

The page font covers:
- Latin text and digits;
- °;
- the true minus;
- the en dash.

It does not cover ≤, ≥, → or ←; the browser draws those from the system font. That is acceptable in body text. Keep them out of display-size headings.

## Checks

Run all of these. If one fails, fix the cause and rerun all of them. Report each result with its number.

```
- [ ] 1 Rendered font, sizes, contrast, overflow (scripts/audit.js)
- [ ] 2 No raw colours, no hyphen minus (scripts/check_page.py)
- [ ] 3 Greyscale
- [ ] 4 Widths 1280 × 800 and 375 × 812
- [ ] 5 Console clean
- [ ] 6 Numbers trace to results files
```

1. **`scripts/audit.js`: what is rendered, not what the CSS asks for.**
   - Pass the file's text to the browser's JavaScript tool (it uses top-level `await`), or paste it into the devtools console after the page loads.
   - Why it's needed: `getComputedStyle().fontFamily` only echoes the CSS, and `document.fonts.check()` returns true even when no font is registered.

   Pass:
   - every `fonts` entry is `loaded`;
   - every `families` stack starts with Libre Franklin;
   - `sizes` are only 15, 17, 22–28 and 32–44 px;
   - `lowContrast` is empty (no text under 4.5:1 against its own background);
   - `overflowX` is false;
   - `offPalette` is empty.
2. **`scripts/check_page.py`:** run `uv run --no-project python scripts/check_page.py PAGE.html`. Pass: both counts are 0 (raw colours outside the theme block; hyphen-minus before a digit in visible text). For a new colour pair, run `uv run --no-project python scripts/contrast.py FOREGROUND BACKGROUND`: text needs ≥ 4.5:1, marks ≥ 3:1.
3. **Greyscale:** apply `filter: grayscale(1)` to the root and screenshot each page figure. Every series must stay identifiable by a label, shape, dash or lightness.
4. **Widths:** at 1280 × 800 and 375 × 812, check that nothing scrolls sideways, chart labels don't collide, and no unit sits alone on a line.
5. **Console:** no errors.
6. **Numbers:** every number traces to a results file.
