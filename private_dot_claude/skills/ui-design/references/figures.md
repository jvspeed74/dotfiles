# PNG figures (matplotlib)

Read with `SKILL.md`, which holds the palette and its rules. Paths are relative to the skill's folder.

## Build

Use `assets/figure_style.py`: call `register_fonts()` once, then `styled_figure`, `axis_labels`, `panel_title`, `legend` and `frame`, and finally `save`. The module holds the palette constants and the size conversion `pt(px)`.

```python
import sys
sys.path.insert(0, ".claude/skills/ui-design/assets")  # or ${CLAUDE_SKILL_DIR}/assets
import figure_style as fs

fs.register_fonts()
fig, (ax,) = fs.styled_figure(5.2)
ax.plot(x, y, color=fs.SERIES[0], marker="o")
fs.axis_labels(ax, "Mean disc temperature (°C)", "Brake gain (g per full pedal)")
fs.legend(ax, handles, loc="lower right")
fs.frame(fig, "Brake gain versus disc temperature: Oreca 07 LMP2, Indianapolis Road Course",
         "Steady, straight-line braking at 30–80 % pedal.", "Source: results/c08.json.")
fs.save(fig, path)
```

## Rules

- **Size:** design for display at 900 px wide (9 in at 100 px/in), and save at 2× (200 dpi). At that display size the text matches pages:

  | Text | Size | Weight / colour |
  |---|---|---|
  | Title | 22 px | 800 |
  | Subtitle | 17 px | secondary ink |
  | Panel titles | 17 px | 600 |
  | Axis labels | 15 px | 600, ink |
  | Ticks, legends, footnotes | 15 px | secondary ink |
- **Font:** Libre Franklin, from the static TTFs in `assets/` (400, 600, 800), because matplotlib reads neither WOFF2 nor variable fonts. DejaVu Sans is listed second, only to draw glyphs Libre Franklin lacks, such as →. matplotlib may log "Failed to find font weight … for DejaVu Sans"; that is harmless.
- **Frame:**
  - background `#fcfcfb`;
  - gridlines `#e1e0d9`;
  - left and bottom spines `#c3c2b7`;
  - no top or right spine.
- **Labels:**
  - a formal, descriptive title naming subject and scope;
  - a subtitle stating population and method;
  - panel titles "(a) …";
  - every axis labelled with its quantity and unit;
  - legends titled when they encode a variable, and placed below the axes or in an empty corner, never over data or labels;
  - a footnote with definitions, exclusions and the source data file;
  - no line drawn across a gap in the data.
- **Colour:** meaning per figure, set by the legend, keeping a project's entity mapping across its figures (`SKILL.md` §3).
  - Markers get a 0.9 pt ring in the background colour (`edgecolors`).
  - Context bands (noise, IQR) use `#898781` at 25–30 % opacity.
  - Reference lines use `#898781`, dotted, with a direct label giving their value.

## Checks

Run all of these on the saved PNG. If one fails, fix the cause and rerun all of them.

```
- [ ] 1 Looked at the PNG
- [ ] 2 Series names
- [ ] 3 Numbers trace to results files
```

1. **Look at the PNG:**
   - legends clear of data and labels;
   - no empty band above the footnote;
   - no missing-glyph boxes;
   - text at the sizes above.
2. **Series names:** every series is named in the legend or by a direct label. Colour alone is enough to tell series apart in a PNG figure. The user chose this, because extra marker shapes and dashes make figures harder to read for most readers. So don't add shapes, dashes or filled, hollow or half-filled markers just to survive greyscale. Marker shape still encodes a variable where the figure needs one, such as session type.
3. **Numbers:** every plotted value and every number in a label traces to a results file. Minus signs are U+2212, matplotlib's default.
