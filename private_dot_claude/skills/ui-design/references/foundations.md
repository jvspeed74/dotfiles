# Foundations

Each rule in `SKILL.md` traces to one of these principles. Use them to reason about a case the skill does not settle, then ask the user (`SKILL.md` §1).

| # | Principle | Source | Rule it gives |
|---|---|---|---|
| F1 | Scale and hierarchy | NN/g, *5 Principles of Visual Design*; *Visual Hierarchy in UX* | At most 3 size levels for content, plus a display size. At most 2 large elements per view. Hierarchy comes from contrast of value and saturation, not hue alone. |
| F2 | Contrast is not a dimmer | NN/g | Never fade text below legible contrast to de-emphasise it. Use the secondary ink token. |
| F3 | Proximity groups | NN/g (Gestalt) | Spacing shows belonging: a heading sits closer to its own content than to the section before. |
| F4 | Body text | Butterick, *Practical Typography* | Body 15–25 px on screen; line spacing 120–145 %; 45–90 characters a line. No monospace in prose. Underline only links. Bold and italic sparingly, never together. |
| F5 | Meaning in tokens | Cognite Aura; IBM Carbon | Primitives are raw values that components never use directly; semantic tokens are named for their purpose. Status colours are never decorative, because decoration trains readers to ignore real status. |
| F6 | Grey carries context | Datawrapper, *What to consider when choosing colors* | Context in grey, colour for the focus. The same colour for the same thing. At most 7 colours in one chart. Explain what each colour encodes. |
| F7 | Chart contrast | WCAG 2.2 SC 1.4.11 | Meaningful marks ≥ 3:1 against the background; gridlines are exempt. |
| F8 | Not colour alone | WCAG 2.2 SC 1.4.1 | Every colour cue is paired with a label, word, shape, dash or symbol. |
| F9 | Text contrast | WCAG 2.2 SC 1.4.3 | Text ≥ 4.5:1 against its own background. |
| F10 | Emphasis guides | The user | Colour, weight and symbols exist to steer a reader through text so they don't miss what matters. Use them deliberately, with one job per device. Don't strip them out. |

## Sources

- https://www.nngroup.com/articles/principles-visual-design/
- https://www.nngroup.com/articles/visual-hierarchy-ux-definition/
- https://practicaltypography.com/summary-of-key-rules.html
- https://practicaltypography.com/monospaced-fonts.html
- https://www.datawrapper.de/blog/colors
- https://www.datawrapper.de/blog/colors-for-data-vis-style-guides
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color
- https://carbondesignsystem.com/data-visualization/color-palettes/
- https://docs.cognite.com/aura-design-system/foundations/color
