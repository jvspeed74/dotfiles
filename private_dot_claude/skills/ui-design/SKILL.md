---
name: ui-design
description: The user's UI design standard for anything a reader sees, on any topic. It sets colour meaning, the font and type scale, emphasis, symbols, chart and figure styling, Markdown conventions and verification, and bundles the theme, figure and check files to copy. It applies when designing, restyling or reviewing an artifact or HTML page, a dashboard or tool, a matplotlib figure, a Markdown report or document, or any other UI, and when a task touches only colours, fonts, labels, legends, emphasis or icons. Controls, forms, motion and dashboard layouts are not specified yet; they need the user's decision.
---

# UI design standard

This skill records what the user wants a reader to see, and why. The user set it on 2026-12-13. It applies to any subject. Examples come from the first page it was applied to, a motorsport telemetry report (wing levels, tyre temperature, lap time): treat them as illustrations and use the subject's own entities and outcomes.

## Always

1. **Light only.** No dark theme, no theme switch. Open layout on `#fcfcfb`, hairline rules between sections, no panels around charts.
2. **Libre Franklin only**, weights 400, 600 and 800, on pages and in figures. Never monospace.
3. **Nothing smaller than 15 px.**
4. **One palette** for pages and figures (§3). Data colours mean what each figure's legend or labels say. UI colours have one meaning each.
5. **Emphasis guides the reader.** Each device (colour key, verdict colour, bold, italic, symbol) has one job (§4). Use it; don't strip it out.
6. **Verify before reporting done** (§7). If a check fails, fix it and rerun every check.
7. **Ask the user before any unsettled design choice** (§1), with the fallback when nobody can be asked.

## Files

Paths are relative to this skill's folder (`${CLAUDE_SKILL_DIR}` in Claude Code) unless they start with `studies/`.

| Read | When |
|---|---|
| `references/pages.md` | Building or reviewing an HTML page or artifact: components, assembly, font embedding, markup examples, page checks |
| `references/setup_report_example.html` | Seeing what an accepted finished page looks like: open it in a browser or read its markup. A reference, not a template to copy |
| `references/build_page_example.py` | How that page is assembled from results JSON, the theme and the font. A reference, not a template to copy; it does not run here |
| `references/figures.md` | Making or reviewing a matplotlib figure |
| `references/markdown.md` | Writing a Markdown report or document |
| `references/foundations.md` | Reasoning about a case this skill doesn't settle: the principles behind every rule, with sources |

The `assets/` folder holds `theme.css`, `icons.svg`, `charts.js`, `page.js`, `figure_style.py` and the font files. The `scripts/` folder holds `audit.js`, `check_page.py` and `contrast.py`. The worked example is a pair: `references/build_page_example.py` builds `references/setup_report_example.html`, a page the user accepted. Both were copied from `studies/indianapolis-lmp2-setup-comp/` in the `lmu-telemetry` repository, where the script runs against that study's `results/*.json` and font; here they are for reading only, the script does not run, and the page is a snapshot.

**Requirements:**
- Python with `uv`, and `matplotlib` for figures;
- a browser that can run JavaScript, for `audit.js`.

## Terms

- **Page:** an HTML page or artifact.
- **Page figure:** an SVG chart drawn on a page.
- **PNG figure:** a matplotlib figure.
- **Figure:** either kind.
- **Icon:** the SVG drawing. **Symbol:** the meaning an icon (or, in Markdown, an emoji) carries.
- **Bold:** weight 600 in running text; headings use 800.
- **Verdict:** a result that is better or worse for the outcome the page is about. Examples: lap time in a motorsport study; cost, latency or accuracy elsewhere.

## 1. Authority

- **The user is the final say on design.** When a choice is not settled here, ask before building it. Give 2–4 concrete options, with a short preview where a picture helps; recommend one; say what the choice changes. Don't decide silently, and don't decide and flag it afterwards.
- **Fallback when nobody can be asked** (a scheduled, background or subagent run):
  - pick the option closest to the settled rules;
  - mark it provisional where it appears: a caveat note on a page, a `> [!NOTE]` in Markdown, the footnote of a figure;
  - list every provisional choice in the final report, for the user to decide.
- **This skill takes precedence over generic design guidance** where they conflict. That includes the artifact server's design guide, the `dataviz` skill and widget rules. Examples:
  - they ask for dark mode;
  - they use other palettes;
  - they allow text down to 13 px.
- **Precision still applies to every word.** The user's global CLAUDE.md rules on *Precision* and *Metrics* hold: every number has a stated basis and bound, and there are no vague quantifiers.

## 2. Type and spacing

| Role | Size | Weight |
|---|---|---|
| Display (h1) | `clamp(32px, 3.6vw, 44px)` | 800 |
| Section titles (h2), stat-tile numbers | `clamp(22px, 2.4vw, 28px)` | 800 |
| Body | 17 px, line-height 1.55 | 400 |
| Small: ticks, legends, captions, notes, table headers, tags, navigation | 15 px | 400; 600 for labels |

These are the only sizes. `scripts/audit.js` checks for exactly them, so if the scale changes, change both.

- **Prose:** lines of at most 70 characters.
- **Headings:** state the finding as a sentence, not a topic label. Example: "Lap time falls steeply until the carcass reaches 55.5 °C, then flattens".
- **Numbers:**
  - every minus is the true minus (−, U+2212);
  - in large figures, join each unit to its number with a non-breaking space.
- **Digits are proportional.** Libre Franklin's digits come in 9 different widths, and it has no tabular-figures feature, so `font-variant-numeric: tabular-nums` does nothing. Right-align columns that hold only numbers, and give every value in a column the same number of decimals.
- **Spacing:** 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 px only.
- **Radius:** 8 px for tiles, 6 px for tags.

## 3. Colour

### UI tokens: one meaning each

| Token | Value | Meaning | Contrast on page |
|---|---|---|---|
| `--page` | `#fcfcfb` | Page and figure background | — |
| `--tile` | `#f2f1ec` | Stat-tile and table-header fill | — |
| `--neutral-bg` | `#e6e5df` | Neutral tag fill | — |
| `--ink` | `#0b0b0b` | Primary text, titles, values | 19.2:1 |
| `--ink-2` | `#52514e` | Secondary text (captions, ticks, legends, notes); fitted model lines | 7.7:1 |
| `--muted` | `#898781` | Context marks: noise and IQR bands, baselines, reference lines, superseded results. **Never text.** | 3.5:1 |
| `--rule` / `--grid` | `#c3c2b7` / `#e1e0d9` | Section and table rules / gridlines | decorative |
| `--accent` | `#1f63b5` | Links, focus, current navigation item. **Never data.** | 5.8:1 |
| `--better` on `--better-bg` | `#007000` on `#e4f2e4` | Verdict: better | 5.5:1 |
| `--worse` on `--worse-bg` | `#b91c1c` on `#fbe5e3` | Verdict: worse | 5.4:1 |
| `--caution` | `#946400` | Caveat symbol | 5.0:1 |

**Verdict colours.** Green and red mean better and worse, and nothing else.
- They always come with a sign, a number or a word that says which.
- Use them only for a measured or resolved verdict.
- Never for a null result, a neutral reading or decoration.

### Data colours: one palette, meaning per figure

| Slot | Token | Hue | Value | Text shade, for words in prose |
|---|---|---|---|---|
| 1 | `--series-1` | blue | `#2a78d6` | `#266dc3` |
| 2 | `--series-2` | orange | `#eb6834` | `#c04413` |
| 3 | `--series-3` | aqua | `#1baf7a` | `#137c57` |
| 4 | `--series-4` | yellow | `#eda100` | `#946400` |
| 5 | `--series-5` | pink | `#e87ba4` | `#cf2464` |
| 6 | `--series-6` | green | `#008300` | not used for data on pages |

**One palette for pages and figures.** These exact hues serve both, so pages and figures look the same; the user chose them over any page-specific palette.
- **Slot order.** Assign slots in order, blue first, unless an entity mapping applies.
- **Meaning is per figure**, set by that figure's legend or labels. A page figure uses the same colours as its PNG counterpart.
- **Entity mappings hold across figures.** Keep a project's fixed entity-to-colour mapping in every figure that shows that entity. Example: wing P3 = slot 1, P4 = slot 3, P5 = slot 2.

**Exact hues are kept, even under 3:1.** Aqua is 2.74:1, pink 2.62:1 and yellow 2.11:1 on the page; the user chose exact hues over darkened ones. So:
- every series is named by a direct label or legend text;
- markers get a ring in the background colour: 1.5 px on pages, 0.9 pt in PNG figures.

**Prose and slot 6.**
- A word naming a series uses the slot's text shade (each ≥ 5:1), never the raw hue.
- Slot 6 stays off page data, so it never competes with the verdict green.

**Shared value.** `--caution` and the slot 4 text shade are both `#946400`. A caveat is always the hazard icon, and a series word always has its swatch, so shape tells them apart.

## 4. Emphasis and symbols

Aim for the reference page's density: 1–3 emphasised spans per paragraph, each doing its job.

| Device | Job |
|---|---|
| **Colour key** | A word naming a plotted series, tying the prose to the figure beside it. A swatch in the series colour (dot, ring or band, matching the mark drawn) plus the word in the series text shade, semibold. A grey context mark uses `--muted` with `--ink-2` text. |
| **Verdict colour** | A verdict number or phrase, in green or red, semibold |
| **Bold** | The takeaway claim or number of a paragraph; the lead phrase of a list item |
| **Dim** (`--ink-2`) | A null reading in a table ("no signature"), so readings with an effect stand out |
| *Italic* | A defined term on first use |
| Underline | Links only |

**Symbols.** On pages, symbols are SVG icons from `assets/icons.svg`; Markdown uses colour emoji instead (`references/markdown.md`). An icon leads a tag, a table cell, a note or a list item, never the middle of a sentence. Each icon carries its own colour (`.ic-*` in `theme.css`).

| Icon | Colour | Meaning |
|---|---|---|
| `check` (circle with tick) | `--better` | Better |
| `alert` (circle with !) | `--worse` | Worse |
| `minus` (circle with dash) | `--ink-2` | Nothing found |
| `hazard` (triangle with !) | `--caution` | A caveat that limits how far a result holds |
| `todo` (checkbox) | `--ink` | An action for the next session or step |

A new icon, emphasis device, UI colour or entity mapping is a design choice: ask (§1).

## 5. Surfaces

- **Pages:** read `references/pages.md`.
- **PNG figures:** read `references/figures.md`.
- **Markdown:** read `references/markdown.md`.
- **Any other UI:** apply §1–§4. Controls (buttons, inputs, toggles), forms, interaction states, motion and dashboard layouts are not specified. Ask before designing them, then record the decision in this skill.

## 6. Open items: ask before deciding

- Controls, forms, interaction states, motion, dashboard layouts.
- Any new icon, emphasis device, UI colour or entity mapping.
- Any departure from a settled rule, including one that generic guidance asks for.

## 7. Verification gate

A page or figure is done only when its checks pass. The checks are in `references/pages.md` (§ Checks) and `references/figures.md` (§ Checks).

- **Fail means rerun.** If any check fails, fix the cause and rerun every check; don't report a partial pass.
- **Report the numbers** each check printed.
