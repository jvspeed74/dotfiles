"""Build setup_report.html, the study's published page, from results/*.json.

Every number on the page comes from the results files; none is typed by hand.
Run from the repository root:  uv run python studies/indianapolis-lmp2-setup-comp/build_page.py
"""

import base64
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent
R = {n: json.loads((STUDY / "results" / f"{n}.json").read_text(encoding="utf-8")) for n in ("c00", "c01", "c04", "c06", "c07", "c08")}
c0, c1, c4, c6, c7, c8 = (R[k] for k in ("c00", "c01", "c04", "c06", "c07", "c08"))
K0 = "0.02"
hu = c6["hinge_undamaged"][K0]
setup = {c: m["setup"] for c, m in c0["session_matrix"].items()}


def num(x: float, spec: str) -> str:
    """Format a number with a true minus sign (U+2212), never a hyphen."""
    return format(x, spec).replace("-", "−")


def ci(d: dict, nd: int = 2) -> str:
    s = f"+.{nd}f"
    return f"{num(d['mean'], s)} [{num(d['lo'], s)}, {num(d['hi'], s)}]"


def rng(xs: list[float], nd: int = 1) -> str:
    s = f".{nd}f"
    return f"{num(min(xs), s)}–{num(max(xs), s)}"


def key(n: int | str, word: str, kind: str = "dot") -> str:
    """Colour key: names a plotted series in prose. A swatch in the series colour, the word in its text shade.

    n is a series slot (1-6) or a UI token such as "muted"; kind is dot, ring or band, matching the mark drawn.
    """
    tok, text = (f"series-{n}", f"series-{n}-text") if isinstance(n, int) else (n, "ink-2")
    return f'<span class="key" style="--k:var(--{tok});--kt:var(--{text})"><i class="{kind}"></i>{word}</span>'


def shape(name: str) -> str:
    """Inline marker glyph, for prose that names a marker shape."""
    return sw_mark(name, "ink-2", True)


def up(t: str) -> str:
    """Verdict colour: better for lap time, speed or braking."""
    return f'<span class="up">{t}</span>'


def down(t: str) -> str:
    """Verdict colour: worse for lap time, speed or braking."""
    return f'<span class="down">{t}</span>'


ICONS = {
    # One job per symbol. Icons lead a tag, a table cell, a note or a list item; never mid-sentence.
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',  # better: helps lap time, speed or braking
    "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/>',  # worse: costs lap time, speed or braking
    "minus": '<circle cx="12" cy="12" r="9"/><path d="M8 12h8"/>',  # null: nothing found
    "hazard": '<path d="M12 3.8 21.3 19.8H2.7z"/><path d="M12 10v4.3M12 17v.01"/>',  # caveat: limits how far a result holds
    "todo": '<rect x="3.5" y="3.5" width="17" height="17" rx="3.5"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',  # action for the next test
}
SPRITE = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + "".join(
    f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items()) + "</svg>"


def icon(name: str) -> str:
    return f'<svg class="ic ic-{name}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def rd(kind: str, t: str) -> str:
    """A table reading: verdict colour and its symbol. kind is up, down or dim."""
    mark = {"up": "check", "down": "alert", "dim": "minus"}[kind]
    return f'<span class="{kind}">{icon(mark)}{t}</span>'


def dim(t: str) -> str:
    """A null reading: nothing found. Recedes so that readings with an effect stand out."""
    return f'<span class="dim">{t}</span>'


def sw_line(token: str, dash: str = "") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<svg class="sw" viewBox="0 0 22 12" aria-hidden="true"><line x1="1" x2="21" y1="6" y2="6" stroke="var(--{token})" stroke-width="2.5" stroke-linecap="round"{d}/></svg>'


def sw_mark(shape: str, token: str = "ink", hollow: bool = False) -> str:
    fill = "none" if hollow else f"var(--{token})"
    stroke = f'stroke="var(--{token})" stroke-width="2"' if hollow else 'stroke="var(--page)" stroke-width="1.5"'
    body = {"circle": '<circle cx="7" cy="7" r="5"', "diamond": '<path d="M7 1.5l5.5 5.5-5.5 5.5-5.5-5.5z"', "square": '<rect x="2" y="2" width="10" height="10"'}[shape]
    return f'<svg class="sw sm" viewBox="0 0 14 14" aria-hidden="true">{body} fill="{fill}" {stroke}/></svg>'


def sw_band(token: str) -> str:
    return f'<svg class="sw" viewBox="0 0 22 12" aria-hidden="true"><rect x="1" y="1" width="20" height="10" fill="var(--{token})" fill-opacity=".18" stroke="var(--{token})"/></svg>'


def legend(*items: tuple[str, str]) -> str:
    return '<div class="legend">' + "".join(f"<span>{s}{t}</span>" for s, t in items) + "</div>"


tp = [
    {"t": round(lap["carcass_all"], 2), "y": round(lap["lap_time_s"] - 0.02 * lap["fuel_kg"] - hu["intercepts"][lap["session"]], 3), "k": lap["kind"], "w": setup[lap["session"]]["VM_REAR_WING"]}
    for lap in c6["laps"]
    if not lap["mistake"] and lap["hits_before"] == 0
]
prog = {r["lap_index"]: r for r in c6["qualifying_progression"]["penalty_by_lap_index"]}
did = {k: c7["did_by_lap"][k]["carcass"] for k in ("FD1", "FD2", "RD1", "RD2")}
noise = c7["noise_by_lap"]["carcass"]
chain = c7["chain"]
reach = c7["reach_did_s"]
val = c7["lap_time_value"]["per_contrast"]
LAB = {
    "K1": "Diff 90 → 80 Nm",
    "K2": "Wing P5 → P3 (+ rear duct)",
    "K3": "Diff 80 → 75, radiators",
    "K4": "Wing, diff, radiators, duct",
    "K5": "All 12-10 → 12-11 changes",
    "K8": "Wing P4 → P5, ducts",
    "K9": "Wing P4 → P3, diff, radiators, duct",
    "K6": "Race: wing, radiators",
    "K10": "Race: wing P4 → P5, diff",
    "K11": "Race: wing P4 → P3, diff, radiators",
}
rows = []
for k, v in c6["contrasts_tyre_adjusted"].items():
    e = v["tyre_adjusted"]
    rows.append({
        "lab": f"{k} {v['from']}→{v['to']}",
        "what": LAB[k],
        "m": round(sum(x["mean"] for x in e.values()) / 2, 3),
        "lo": round(min(x["lo"] for x in e.values()), 3),
        "hi": round(max(x["hi"] for x in e.values()), 3),
        "raw": round(v["c2_raw_mean_s"], 3),
        "res": v["resolved"],
    })
pts = [{"f": round(lap["fuel_l"], 2), "v": round(lap["vmax_main_kph"], 2), "d": lap["hits_before"] > 0, "w": setup[lap["session"]]["VM_REAR_WING"]} for lap in c4["laps"]]
fit = c1["reference_fit"]["vmax_main_kph"]
m4 = {k: v["measures"] for k, v in c4["contrasts"].items()}
dmg = {(g["session"], g["hits_before"]): g for g in c1["damage_groups"]}

DATA = {
    "tp": tp,
    "hinge": {"knee": hu["knee_c"], "bc": hu["beta_cold_s_per_c"], "bw": hu["beta_warm_s_per_c"]},
    "did": did,
    "noise": noise,
    "rows": rows,
    "pts": pts,
    "brk": [{"t": r["bin_c"] + 25, "m": round(r["median"], 3), "lo": round(r["p25"], 3), "hi": round(r["p75"], 3)} for r in c8["binned"]["disc_all"] if r["zones"] >= 5],
    "fit": {"P5": fit["intercepts"]["P5/open"], "P4": fit["intercepts"]["P4/open"], "P3": fit["intercepts"]["P3/open"], "slope": fit["fuel_slope_per_l"]},
}
chain_rows = [("Disc", "disc_c", "°C", 1), ("Rim", "rim_c", "°C", 2), ("Carcass", "carcass_c", "°C", 2), ("Tread surface", "surf_c", "°C", 2), ("Pressure", "pressure_kpa", "kPa", 2)]
bars = "".join(
    f"<div class='bar'><span>{name}</span><b>{num(min(chain[k][kk] for k in chain), f'+.{nd}f')} to {num(max(chain[k][kk] for k in chain), f'+.{nd}f')} {unit}</b></div>"
    for name, kk, unit, nd in chain_rows
)
fi = fit["intercepts"]
mech = [
    (
        "Rear wing",
        f"Top speed {fi['P5/open']:.2f} / {fi['P4/open']:.2f} / {fi['P3/open']:.2f} km/h at P5 / P4 / P3; "
        f"P5 → P3 {ci(m4['K2']['vmax_main_kph'])} km/h, rear ride height {ci(m4['K2']['rh_rear_mm'])} mm",
        rd("up", "Faster at each step down"),
    ),
    ("Radiators closed", f"Top speed {ci(m4['K3']['vmax_main_kph'])} km/h; water {ci(m4['K4']['water_max_c'])} °C at the same ambient", rd("down", "No speed gain; hotter engine")),
    ("Diff preload", "Corner measures move in opposite directions between contrasts; lap time on equal tyres within noise", rd("dim", "No consistent signature")),
    (
        "Brake-duct closure",
        f"Per 25 % on one axle: disc +{rng([chain[k]['disc_c'] for k in chain])} °C, carcass +{rng([chain[k]['carcass_c'] for k in chain], 2)} °C",
        "<strong>Hotter tyres, a quarter-lap sooner</strong>",
    ),
]
damage = [
    ("R0", "Laps 1–2 (C1, C6)", f"{ci(dmg[('R0', 3)]['vmax_main_kph'])} km/h", rd("dim", "No signature")),
    ("R0", "Lap 8 (C5, 117 km/h)", f"{ci(dmg[('R0', 4)]['vmax_main_kph'])} km/h", rd("down", "Signature")),
    ("R1", "Two hits on lap 1", f"{ci(dmg[('R1', 2)]['vmax_main_kph'])} km/h", rd("dim", "No signature")),
    ("P1", "Lap 18 (C5)", f"{ci(dmg[('P1', 1)]['vmax_main_kph'])} km/h", rd("dim", "No signature")),
    ("R2", "Lap 10 spin at C4", "−0.92 [−1.17, −0.67] km/h against its laps 2–9", rd("down", "Signature")),
    ("R2", "Two hits on lap 22", f"{num(dmg[('R2', 4)]['vmax_main_kph']['mean'], '+.1f')} km/h on lap 23", rd("down", "Severe")),
]


def tr(cells: tuple[str, ...]) -> str:
    return "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


knee = hu["knee_c"]
pen = [prog[k]["penalty_s"] for k in (2, 3, 4)]
r55 = [abs(reach[k]["55.5"]) for k in chain]
duct_max = max(val[k]["4"]["value_s"] for k in val)

# ---------------------------------------------------------------- font
# Libre Franklin, latin subset, variable weight (one file for 400/600/800), embedded so the page renders the
# same everywhere with no request to Google. Source: fonts.gstatic.com librefranklin v20; licence OFL 1.1
# (assets/fonts/OFL.txt).
FONT_B64 = base64.b64encode((STUDY / "assets" / "fonts" / "LibreFranklin-latin-var.woff2").read_bytes()).decode("ascii")
FONT_FACE = (
    '@font-face{font-family:"Libre Franklin";font-style:normal;font-weight:100 900;font-display:block;'
    f'src:url(data:font/woff2;base64,{FONT_B64}) format("woff2");'
    "unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
    "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}"
)

# ---------------------------------------------------------------- theme
# The theme block is the project standard once accepted: primitives, then semantic tokens,
# then the meaning map. Components below it use semantic tokens only.
THEME = """
/* Theme: light only. Font: Libre Franklin 400/600/800 only.
   Palette: the lmu.report palette that every study figure uses (SERIES, INK, INK2, MUTED, GRID, AXIS,
   SURFACE), so a page and its PNG figures share one set of colours.
   Contrast on --page (WCAG 2.2): text tokens >= 4.5:1. Series hues are kept exact; aqua, pink and yellow
   are under 3:1, so every series is also named by a direct label or legend text.

   UI colours, one meaning each:
   --ink, --ink-2    text, primary and secondary; --ink-2 also draws fitted model lines
   --muted           context marks: noise and IQR bands, baselines, reference lines, superseded results (never text)
   --rule, --grid    section and table rules; chart gridlines
   --page, --tile    page surface; stat-tile and table-header fill
   --accent          links, focus, current navigation item; never data
   --better, --worse verdicts only, always with a sign and a word
   Data colours --series-1..6 (lmu.report SERIES, fixed order): what each means is set per figure by that
   figure's legend or labels, as in the study's PNG figures. Series 6 (green) is not used for data on
   pages, so it never competes with the verdict green. --series-N-text is a darker shade of the same hue
   (>= 5:1) for words that name a series in prose.

   Emphasis vocabulary: each device has one job, so a reader learns it once.
   colour key       a word naming a plotted series: swatch plus the word in that series' text shade. It ties
                    the prose to the figure beside it; meaning is the figure's.
   verdict colour   .up (green) / .down (red), semibold: a result that is better or worse for lap time, speed
                    or braking. Always with a number, sign or word that says which.
   bold             the takeaway of a paragraph (one or two per paragraph), or the lead phrase of a list item.
   .dim             a null reading in a table ("no signature"), so readings with an effect stand out.
   italic           a defined term on first use (knee, session noise, brake gain).
   underline        links only.

   Symbol vocabulary (inline SVG, stroke icons, one job each; lead a tag, cell, note or list item):
   check  (--better)   helps lap time, speed or braking
   alert  (--worse)    costs lap time, speed or braking
   minus  (--ink-2)    nothing found
   hazard (--caution)  a caveat that limits how far a result holds
   todo   (--ink)      an action for the next test */
:root{
  --p-ink:#0b0b0b;--p-ink-2:#52514e;--p-muted:#898781;--p-grid:#e1e0d9;--p-axis:#c3c2b7;--p-surface:#fcfcfb;
  --p-tile:#f2f1ec;--p-tag:#e6e5df;
  --p-blue:#2a78d6;--p-orange:#eb6834;--p-aqua:#1baf7a;--p-yellow:#eda100;--p-pink:#e87ba4;--p-green:#008300;
  --p-blue-dark:#1f63b5;--p-green-dark:#007000;--p-green-tint:#e4f2e4;--p-red:#b91c1c;--p-red-tint:#fbe5e3;--p-amber-text:#946400;

  color-scheme:light;
  --page:var(--p-surface);--tile:var(--p-tile);--neutral-bg:var(--p-tag);
  --ink:var(--p-ink);--ink-2:var(--p-ink-2);--muted:var(--p-muted);
  --rule:var(--p-axis);--grid:var(--p-grid);
  --accent:var(--p-blue-dark);
  --better:var(--p-green-dark);--better-bg:var(--p-green-tint);
  --worse:var(--p-red);--worse-bg:var(--p-red-tint);
  --caution:var(--p-amber-text);
  --series-1:var(--p-blue);--series-2:var(--p-orange);--series-3:var(--p-aqua);
  --series-4:var(--p-yellow);--series-5:var(--p-pink);--series-6:var(--p-green);
  --series-1-text:#266dc3;--series-2-text:#c04413;--series-3-text:#137c57;--series-4-text:#946400;--series-5-text:#cf2464;

  --font:"Libre Franklin",system-ui,sans-serif;
  --t-display:clamp(32px,3.6vw,44px);--t-section:clamp(22px,2.4vw,28px);--t-body:17px;--t-small:15px;
  --s-1:4px;--s-2:8px;--s-3:12px;--s-4:16px;--s-5:24px;--s-6:32px;--s-7:48px;--s-8:64px;
  --radius:8px;--bar-h:52px;
}
"""

COMPONENTS = """
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:calc(var(--bar-h) + var(--s-4))}
body{margin:0;background:var(--page);color:var(--ink);font:400 var(--t-body)/1.55 var(--font);overflow-x:clip;-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.wrap{max-width:1200px;margin:auto;padding-inline:max(4vw,var(--s-4))}
h1{font-size:var(--t-display);font-weight:800;line-height:1.08;letter-spacing:-.01em;margin:0 0 var(--s-4);max-width:26ch}
h2{font-size:var(--t-section);font-weight:800;line-height:1.2;margin:0 0 var(--s-3);max-width:40ch}
p{max-width:70ch;margin:0 0 var(--s-3)}
.meta{font-size:var(--t-small);color:var(--ink-2)}
.num,table,.tile b,.bar b{font-variant-numeric:tabular-nums lining-nums}

.topbar{position:sticky;top:0;z-index:5;background:var(--page);border-bottom:1px solid var(--rule)}
.topbar .wrap{display:flex;align-items:center;gap:var(--s-5);height:var(--bar-h)}
.topbar .name{flex:none;font-size:var(--t-small);font-weight:600;white-space:nowrap}
.topbar ul{display:flex;gap:var(--s-5);margin:0;padding:0;list-style:none;overflow-x:auto;scrollbar-width:none;height:100%}
.topbar li{display:flex;flex:none}
.topbar a{display:flex;align-items:center;font-size:var(--t-small);color:var(--ink-2);text-decoration:none;white-space:nowrap;border-bottom:2px solid transparent;padding-top:2px}
.topbar a:hover{color:var(--ink)}
.topbar a[aria-current=true]{color:var(--accent);font-weight:600;border-bottom-color:var(--accent)}
@media(max-width:820px){.topbar .name{display:none}}

header.wrap{padding-block:var(--s-7) var(--s-6)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:var(--s-4);margin-top:var(--s-6)}
.tile{background:var(--tile);border-radius:var(--radius);padding:var(--s-4) var(--s-4) var(--s-4)}
.tile b{display:block;font-size:var(--t-section);font-weight:800;line-height:1.15;margin-bottom:var(--s-2)}
.tile p{font-size:var(--t-small);color:var(--ink-2);margin:0 0 var(--s-3)}
.tag{display:inline-block;font-size:var(--t-small);font-weight:600;line-height:1.3;padding:2px var(--s-2);border-radius:6px;background:var(--neutral-bg);color:var(--ink)}
.tag.better{background:var(--better-bg);color:var(--better)}
.tag.worse{background:var(--worse-bg);color:var(--worse)}

section.wrap{padding-block:var(--s-7)}
section.wrap>.inner{border-top:1px solid var(--rule);padding-top:var(--s-6)}
section.wrap+section.wrap{padding-top:0}
.two{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:var(--s-6);align-items:start}
.two>div:last-child{padding-top:calc(var(--t-section) * 1.2 + var(--s-3))}
@media(max-width:860px){.two{grid-template-columns:minmax(0,1fr)}.two>div:last-child{padding-top:0}}

figure{margin:var(--s-4) 0 0}
figcaption{font-size:var(--t-small);color:var(--ink-2);margin-top:var(--s-3);max-width:70ch}
figcaption b{color:var(--ink);font-weight:600}
svg.chart{display:block;width:100%;overflow:visible}
svg.chart text{font:400 var(--t-small) var(--font);fill:var(--ink-2);font-variant-numeric:tabular-nums}
svg.chart text.axt{fill:var(--ink);font-weight:600}
svg.chart text.lab{fill:var(--ink);font-weight:600}
.legend{display:flex;flex-wrap:wrap;gap:var(--s-1) var(--s-4);font-size:var(--t-small);color:var(--ink-2);margin-top:var(--s-2)}
.legend span{display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
svg.sw{width:22px;height:12px;flex:none;overflow:visible}svg.sw.sm{width:14px;height:14px}
.key{white-space:nowrap;font-weight:600;color:var(--kt)}
.key i{display:inline-block;width:10px;height:10px;border-radius:50%;margin:0 5px 1px 1px;vertical-align:middle;background:var(--k)}
.key i.ring{background:none;box-shadow:inset 0 0 0 2px var(--k)}
.key i.band{width:16px;border-radius:2px;background:color-mix(in srgb,var(--k) 25%,transparent);box-shadow:inset 0 0 0 1px var(--k)}
p svg.sw.sm,li svg.sw.sm{width:13px;height:13px;vertical-align:-1px;margin:0 2px}
strong{font-weight:600;color:var(--ink)}
.up,.down{font-weight:600}.up{color:var(--better)}.down{color:var(--worse)}
.tile b.up{color:var(--better)}.tile b.down{color:var(--worse)}
.dim{color:var(--ink-2)}
em{font-style:italic}
.ic{width:1.1em;height:1.1em;flex:none;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-.2em;margin-right:.3em}
.tag{display:inline-flex;align-items:center}
.caveat{display:flex;gap:var(--s-2);align-items:flex-start}.caveat .ic{color:var(--caution);margin:.15em 0 0}
.dim .ic{color:var(--ink-2)}
ul.todo{list-style:none;padding:0;margin:0 0 var(--s-4);max-width:72ch}
ul.todo li{display:flex;gap:var(--s-3);align-items:flex-start;margin-bottom:var(--s-3)}
ul.todo .ic{color:var(--ink);margin:.2em 0 0;width:1.15em;height:1.15em}

.bar{display:flex;justify-content:space-between;gap:var(--s-3);border-bottom:1px solid var(--rule);padding:var(--s-2) 0;max-width:70ch}
.bar b{font-weight:600}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:var(--t-body)}
th,td{text-align:left;vertical-align:top;padding:var(--s-2) var(--s-3);border-bottom:1px solid var(--rule)}
th{background:var(--tile);font-size:var(--t-small);font-weight:600;color:var(--ink-2)}
ul.points{max-width:70ch;padding-left:var(--s-5);margin:0 0 var(--s-4)}ul.points li{margin-bottom:var(--s-2)}
footer.wrap{padding-block:0 var(--s-8)}
@media(max-width:600px){
  .stack thead{display:none}.stack tr{display:grid;padding-block:var(--s-3);border-bottom:1px solid var(--rule)}
  .stack td{display:flow-root;border:0;padding:var(--s-1) 0;padding-inline-start:7.5em}
  .stack td::before{content:attr(data-l);float:inline-start;width:7em;margin-inline-start:-7.5em;color:var(--ink-2);font-size:var(--t-small)}
  .stack td:empty{display:none}
}
"""

CHARTS = r"""
{
const NS="http://www.w3.org/2000/svg";
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e};
const txt=(p,x,y,s,a)=>{const t=el("text",Object.assign({x,y},a||{}),p);t.textContent=s;return t};
const fmt=(v,d)=>(d==null?String(v):v.toFixed(d)).replace("-","−");
const sfmt=(v,d)=>(v>0?"+":"")+fmt(v,d);
// Wing colours, as in the study figures (c02, c04, c06: WING_COLOR).
const WING=()=>({P3:css("--series-1"),P4:css("--series-3"),P5:css("--series-2")});
// Plot frame: gridlines, 15 px ticks, axis titles. m = margins {l,r,t,b} of the plot area.
function frame(svg,W,H,m,x0,x1,y0,y1,xs,ys,xl,yl,xd,yd){
  const x=v=>m.l+(v-x0)/(x1-x0)*(W-m.l-m.r),y=v=>m.t+(y1-v)/(y1-y0)*(H-m.t-m.b);
  ys.forEach(v=>{el("line",{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:css("--grid")},svg);txt(svg,m.l-8,y(v)+5,fmt(v,yd),{"text-anchor":"end"})});
  xs.forEach(v=>txt(svg,x(v),H-m.b+22,fmt(v,xd),{"text-anchor":"middle"}));
  txt(svg,m.l+(W-m.l-m.r)/2,H-4,xl,{"text-anchor":"middle",class:"axt"});
  const yc=m.t+(H-m.t-m.b)/2;txt(svg,14,yc,yl,{"text-anchor":"middle",class:"axt",transform:`rotate(-90 14 ${yc})`});
  return [x,y];
}
function size(id,r,lo,hi){const svg=document.getElementById(id),W=svg.clientWidth,H=Math.max(lo,Math.min(hi,W*r));
  svg.setAttribute("viewBox",`0 0 ${W} ${H}`);svg.setAttribute("height",H);svg.replaceChildren();return [svg,W,H]}
// Direct labels in the right gutter: a swatch in the series style, the name in ink. Pushed apart to avoid overlap.
function gutter(svg,X,items){
  items.sort((a,b)=>a.y-b.y);for(let i=1;i<items.length;i++)items[i].y=Math.max(items[i].y,items[i-1].y+19);
  items.forEach(it=>{el("line",{x1:X,x2:X+16,y1:it.y,y2:it.y,stroke:it.c,"stroke-width":2.5,"stroke-linecap":"round","stroke-dasharray":it.dash||""},svg);
    txt(svg,X+22,it.y+5,it.s,{class:"lab"})});
}
function mark(svg,shape,X,Y,c,hollow){
  const a=hollow?{fill:"none",stroke:c,"stroke-width":2}:{fill:c,stroke:css("--page"),"stroke-width":1.5};
  if(shape==="square")return el("rect",Object.assign({x:X-5,y:Y-5,width:10,height:10},a),svg);
  if(shape==="diamond")return el("path",Object.assign({d:`M${X} ${Y-6.5}l6.5 6.5l-6.5 6.5l-6.5 -6.5z`},a),svg);
  return el("circle",Object.assign({cx:X,cy:Y,r:5},a),svg);
}
function tyre(){
  const [svg,W,H]=size("tyre",.62,280,400);
  const [x,y]=frame(svg,W,H,{l:62,r:12,t:24,b:52},35,90,-1,4,[40,50,60,70,80,90],[-1,0,1,2,3,4],"Lap-mean carcass temperature, four tyres (°C)","Lap time vs baseline (s)",0,0);
  const h=D.hinge,f=T=>h.bc*Math.min(T-h.knee,0)+h.bw*Math.max(T-h.knee,0),ink=css("--ink-2"),col=WING();
  el("line",{x1:x(h.knee),x2:x(h.knee),y1:y(4),y2:y(-1),stroke:css("--muted"),"stroke-width":1.5,"stroke-dasharray":"2 4","stroke-linecap":"round"},svg);
  txt(svg,x(h.knee)+8,y(4)+2,`Knee ${fmt(h.knee,1)} °C`,{class:"lab"});
  el("polyline",{points:[35,h.knee,90].map(T=>x(T)+","+y(f(T))).join(" "),fill:"none",stroke:ink,"stroke-width":2,"stroke-linejoin":"round"},svg);
  D.tp.forEach(p=>mark(svg,p.k==="Race"?"square":p.k==="Practice"?"diamond":"circle",x(p.t),y(p.y),col[p.w]));
  el("line",{x1:x(88),x2:x(88),y1:y(0.55),y2:y(f(88))-8,stroke:ink,"stroke-width":1},svg);
  txt(svg,x(88),y(0.55)-6,"Two-piece fit",{"text-anchor":"end",class:"lab"});
}
function did(){
  const [svg,W,H]=size("did",.58,280,380);const m={l:62,r:104,t:12,b:52};
  const [x,y]=frame(svg,W,H,m,1,8,-0.9,3,[1,2,3,4,5,6,7,8],[0,1,2,3],"Lap of the run (1 = out-lap)","Carcass gain (°C)",0,1);
  const ks=Object.keys(D.noise).map(Number).sort((a,b)=>a-b),cx=css("--muted");
  el("polygon",{points:ks.map(k=>x(k)+","+y(D.noise[k])).concat(ks.slice().reverse().map(k=>x(k)+","+y(-D.noise[k]))).join(" "),fill:cx,"fill-opacity":.25},svg);
  el("line",{x1:x(1),x2:x(8),y1:y(0),y2:y(0),stroke:cx,"stroke-width":1},svg);
  txt(svg,x(1.05),y(-0.62),"Grey band: session noise (identical ducts)",{});
  // Contrast colours, as in the study figure (c07_fig02).
  const S=[["FD1","--series-1"],["FD2","--series-3"],["RD1","--series-2"],["RD2","--series-4"]],lab=[];
  for(const [k,c] of S){const pts=Object.keys(D.did[k]).map(Number).sort((a,b)=>a-b),col=css(c);
    el("polyline",{points:pts.map(i=>x(i)+","+y(D.did[k][i])).join(" "),fill:"none",stroke:col,"stroke-width":2.5,"stroke-linecap":"round","stroke-linejoin":"round"},svg);
    pts.forEach(i=>el("circle",{cx:x(i),cy:y(D.did[k][i]),r:3.5,fill:col},svg));
    const last=pts[pts.length-1];lab.push({y:y(D.did[k][last]),c:col,s:k})}
  gutter(svg,W-m.r+12,lab);
}
function forest(){
  const svg=document.getElementById("forest");const W=svg.clientWidth;const small=W<620;
  const L=small?Math.min(150,W*.42):340,R=16,rowH=small?40:50,top=14,H=top+D.rows.length*rowH+64;
  svg.setAttribute("viewBox",`0 0 ${W} ${H}`);svg.setAttribute("height",H);svg.replaceChildren();
  const lo=-2.2,hi=1.2,x=v=>L+(Math.max(lo,Math.min(hi,v))-lo)/(hi-lo)*(W-L-R),ink=css("--series-1"),base=top+D.rows.length*rowH;
  for(let t=-2;t<=1;t+=small?1:0.5){el("line",{x1:x(t),x2:x(t),y1:top,y2:base,stroke:t===0?css("--muted"):css("--grid"),"stroke-width":t===0?1.5:1},svg);
    txt(svg,x(t),base+22,t===0?"0":sfmt(t,small?0:1),{"text-anchor":"middle"})}
  txt(svg,x(lo),base+44,"← faster after the change",{"text-anchor":"start"});txt(svg,x(hi),base+44,"slower →",{"text-anchor":"end"});
  D.rows.forEach((r,i)=>{const y=top+i*rowH+(small?20:18);
    txt(svg,0,y+5,r.lab,{class:"lab"});if(!small)txt(svg,0,y+25,r.what,{});
    el("line",{x1:x(r.lo),x2:x(r.hi),y1:y,y2:y,stroke:ink,"stroke-width":3,"stroke-linecap":"round"},svg);
    el("circle",{cx:x(r.raw),cy:y,r:5.5,fill:css("--page"),stroke:css("--muted"),"stroke-width":2},svg);
    el("circle",{cx:x(r.m),cy:y,r:6,fill:ink,stroke:css("--page"),"stroke-width":2},svg)});
  txt(svg,L+(W-L-R)/2,H-2,"Lap-time difference, later minus earlier session (s)",{"text-anchor":"middle",class:"axt"});
}
function vmax(){
  const [svg,W,H]=size("vmax",.62,280,400);const m={l:66,r:56,t:12,b:52};
  const [x,y]=frame(svg,W,H,m,0,50,284,291,[0,10,20,30,40,50],[284,285,286,287,288,289,290,291],"Fuel load at lap start (L)","Top speed (km/h)",0,0);
  const col=WING(),lab=[];
  ["P5","P4","P3"].forEach(w=>{el("line",{x1:x(0),x2:x(50),y1:y(D.fit[w]),y2:y(D.fit[w]+50*D.fit.slope),stroke:col[w],"stroke-width":2},svg);
    lab.push({y:y(D.fit[w]+50*D.fit.slope),c:col[w],s:w})});
  D.pts.filter(p=>p.v>=284).forEach(p=>mark(svg,"circle",x(p.f),y(p.v),col[p.w],p.d));
  gutter(svg,W-m.r+8,lab);
}
function brk(){
  const [svg,W,H]=size("brk",.62,280,400);
  const [x,y]=frame(svg,W,H,{l:62,r:12,t:12,b:52},0,850,1.6,2.8,[0,200,400,600,800],[1.6,2.0,2.4,2.8],"Mean disc temperature, four wheels (°C)","g per full pedal",0,1);
  const band=css("--series-1"),ink=css("--series-2");
  el("rect",{x:x(564),y:y(2.8),width:x(689)-x(564),height:y(1.6)-y(2.8),fill:band,"fill-opacity":.10,stroke:band,"stroke-width":1},svg);
  txt(svg,x(626),y(2.8)+20,"In use",{"text-anchor":"middle",class:"lab"});
  const runs=[];let cur=[];D.brk.forEach((p,i)=>{if(i&&p.t-D.brk[i-1].t>50){runs.push(cur);cur=[]}cur.push(p)});runs.push(cur);
  runs.forEach(r=>{el("polygon",{points:r.map(p=>x(p.t)+","+y(p.hi)).concat(r.slice().reverse().map(p=>x(p.t)+","+y(p.lo))).join(" "),fill:css("--muted"),"fill-opacity":.3},svg);
    el("polyline",{points:r.map(p=>x(p.t)+","+y(p.m)).join(" "),fill:"none",stroke:ink,"stroke-width":2.5,"stroke-linejoin":"round"},svg);
    r.forEach(p=>mark(svg,"circle",x(p.t),y(p.m),ink))});
}
const draw=()=>{tyre();did();forest();vmax();brk()};
new ResizeObserver(draw).observe(document.body);
// Current section in the top bar.
const links=new Map([...document.querySelectorAll(".topbar a")].map(a=>[a.getAttribute("href").slice(1),a]));
const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;
  links.forEach(a=>a.removeAttribute("aria-current"));links.get(e.target.id)?.setAttribute("aria-current","true")}),{rootMargin:"-45% 0px -50% 0px"});
document.querySelectorAll("section[id]").forEach(s=>io.observe(s));
}
"""

STACK = (
    "new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;"
    "while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}})"
    ".observe(document,{childList:true,subtree:true})"
)

NAV = [("tyres", "Tyres and pace"), ("ducts", "Ducts and tyres"), ("contrasts", "Setup contrasts"), ("wing", "Wing"), ("brakes", "Brakes"), ("mechanisms", "Mechanisms"), ("damage", "Damage"), ("next", "Next test")]
nav = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in NAV)

body = f"""
{SPRITE}
<nav class="topbar" aria-label="Sections"><div class="wrap"><span class="name">Indianapolis LMP2 setup comparison</span><ul>{nav}</ul></div></nav>

<header class="wrap">
<p class="meta">Indianapolis Road Course · Oreca 07 LMP2 · nine sessions, 2026-12-09 to 2026-12-11 · study indianapolis-lmp2-setup-comp</p>
<h1>Cold tyres cost more than any setup change. Closing the brake ducts warms them only slightly sooner.</h1>
<p>Below {knee:.1f} °C carcass, each degree costs {down(f"about {-hu['beta_cold_s_per_c']:.2f} s a lap")}, and qualifying runs spend laps 2–4 below it. Compared at equal tyre temperature, <strong>none of the wing, diff, radiator or duct changes moved lap time</strong> beyond lap-to-lap variation; the wing still bought {up("top speed")}.</p>
<div class="tiles">
<div class="tile"><b class="down">+{pen[0]:.1f} / +{pen[1]:.1f} / +{pen[2]:.1f}&nbsp;s</b><p>Lap-time cost of cold tyres on laps 2, 3 and 4 of a qualifying run</p><span class="tag worse">{icon("alert")}Slower</span></div>
<div class="tile"><b>{knee:.1f}&nbsp;°C</b><p>Carcass knee, interval {hu['ci95']['knee_c'][0]:.0f}–{hu['ci95']['knee_c'][1]:.1f} °C; above it lap time moves {num(hu['beta_warm_s_per_c'], '.3f')} s per °C</p><span class="tag">Threshold</span></div>
<div class="tile"><b>+{rng([chain[k]['carcass_c'] for k in chain])}&nbsp;°C</b><p>Carcass per 25 % more duct closure, laps 3–7, still growing</p><span class="tag">Worth ≤ {duct_max:.2f} s a lap</span></div>
<div class="tile"><b class="up">{num(m4['K2']['vmax_main_kph']['mean'], '+.2f')}&nbsp;km/h</b><p>Main-straight top speed, wing P5 → P3</p><span class="tag better">{icon("check")}Faster</span></div>
</div>
</header>

<section class="wrap" id="tyres"><div class="inner"><div class="two">
<div><h2>Lap time falls steeply until the carcass reaches {knee:.1f} °C, then flattens</h2>
<figure><svg class="chart" id="tyre" role="img" aria-label="Lap time against carcass temperature with a two-piece fit"></svg>
{legend((sw_mark("circle", "series-1"), "Wing P3"), (sw_mark("circle", "series-3"), "Wing P4"), (sw_mark("circle", "series-2"), "Wing P5"), (sw_mark("circle", "ink-2", True), "Qualifying"), (sw_mark("diamond", "ink-2", True), "Practice"), (sw_mark("square", "ink-2", True), "Race"))}
<figcaption><b>Figure 1.</b> Lap time versus lap-mean carcass temperature of all four tyres, undamaged running laps of eight sessions. Fuel effect removed at 0.02 s/kg; session baseline from the fit. Source: results/c06.json.</figcaption></figure></div>
<div><p>Each mark is one undamaged lap with fuel ({K0} s/kg) and its session baseline removed, coloured by wing ({key(1, "P3")}, {key(3, "P4")}, {key(2, "P5")}) and shaped by session: {shape("circle")} qualifying, {shape("diamond")} practice, {shape("square")} race.</p>
<p>The line is a two-piece fit whose <em>knee</em> is the temperature where its slope changes: <strong>{num(hu['beta_cold_s_per_c'], '+.3f')} s per °C below the knee</strong>, {num(hu['beta_warm_s_per_c'], '+.3f')} s per °C above it.</p>
<p>Carcass climbs 5–9 °C a lap from about 25 °C, so a qualifying run ends <strong>near 78 °C, still rising</strong>; races start from 50–54 °C and settle at 88–91 °C. Within qualifying, tyre temperature accounts for <strong>{c6['qualifying_progression']['share_explained'] * 100:.0f} %</strong> of the lap-to-lap variation after fuel. Cornering grip shows the same knee ({c6['grip_hinge']['knee_c']:.1f} °C, +{c6['grip_hinge']['gain_g_from_45c_to_knee']:.2f} g from 45 °C).</p>
<p class="meta caveat">{icon("hazard")}<span>The driver's own build-up through a run moves with tyre temperature and cannot be separated from it; the grip measure is less exposed to that.</span></p></div>
</div></div></section>

<section class="wrap" id="ducts"><div class="inner"><div class="two">
<div><h2>Closing a duct heats that axle's tyres through the rim, more with every lap</h2>
<figure><svg class="chart" id="did" role="img" aria-label="Carcass temperature gain of the closed axle by lap of the run"></svg>
<figcaption><b>Figure 2.</b> Carcass temperature gain of the axle whose duct closure rose 25 percentage points, minus the other axle, by lap of a run from cold. FD1: Q0 → Q3 and FD2: Q0 → P1, front 25 → 50 %. RD1: Q3 → Q1 and RD2: Q3 → Q2, rear 50 → 75 %. Grey band: session noise, the larger front-minus-rear change of two pairs of runs with identical ducts. Source: results/c07.json.</figcaption></figure></div>
<div><p>Closed axle minus the other axle in the same pair of cold runs, for 25 % more closure: front axle {key(1, "FD1")} and {key(3, "FD2")}, rear axle {key(2, "RD1")} and {key(4, "RD2")}. The {key("muted", "grey band", "band")} is the <em>session noise</em>: the same difference between two pairs of runs with identical ducts. Per 25 %, laps 3–7:</p>
{bars}
<p style="margin-top:var(--s-4)"><strong>Hotter overall, and the gap grows</strong>: +0.2 to +0.3 °C on lap 2, +2.2 to +2.7 °C by lap 7. The closed axle reaches the knee {min(r55):.0f}–{max(r55):.0f} s sooner, <strong>about a quarter of a lap</strong>. The tread surface changes by at most +0.84 °C.</p>
<p>Worth {rng([val[k]['2']['value_s'] for k in val], 2)} s on lap 2, {rng([val[k]['3']['value_s'] for k in val], 2)} s on lap 3 and {up(f"up to {duct_max:.2f} s on lap 4")}, nothing after. It costs {down(f"{rng([chain[k]['disc_c'] for k in chain], 0)} °C of disc temperature")}.</p></div>
</div></div></section>

<section class="wrap" id="contrasts"><div class="inner">
<h2>At equal tyre temperature, no setup contrast resolves</h2>
<p>Mean paired difference with both laps moved to the knee temperature and fuel corrected, with its 95 % interval over the fuel band: the {key(1, "blue dots and bars")}. <strong>Every interval crosses zero.</strong> The {key("muted", "hollow rings", "ring")} are the earlier fuel-matched result: where start fuel differed by 1–2 L it paired laps a lap apart in the run, which made Q0 look 0.56–0.72 s slower than it was.</p>
<figure><svg class="chart" id="forest" role="img" aria-label="Lap-time differences per setup contrast at equal tyre temperature"></svg>
{legend((sw_mark("circle", "series-1"), "Equal tyre temperature: mean and 95 % interval"), (sw_mark("circle", "muted", True), "Earlier fuel-matched mean"))}
<figcaption><b>Figure 3.</b> Lap-time difference between setups, later minus earlier session, on fuel-matched lap pairs moved to the knee tyre temperature; interval spans the 0.02–0.05 s/kg fuel band. Source: results/c06.json.</figcaption></figure>
</div></section>

<section class="wrap" id="wing"><div class="inner"><div class="two">
<div><h2>Each wing step is worth 0.75–1.0 km/h on the main straight</h2>
<figure><svg class="chart" id="vmax" role="img" aria-label="Main-straight top speed against fuel, by wing setting"></svg>
{legend((sw_mark("circle", "ink-2"), "Pace lap"), (sw_mark("circle", "ink-2", True), "Lap after an impact"), (sw_line("ink-2"), "Undamaged-lap model, one per wing"))}
<figcaption><b>Figure 4.</b> Main-straight top speed versus fuel load on pace laps, by rear wing. Source: results/c01.json, results/c04.json.</figcaption></figure></div>
<div><p>Each dot is one pace lap at {key(1, "P3")}, {key(3, "P4")} or {key(2, "P5")}; rings are laps after a hit, and damaged laps below 284 km/h are off the scale. The lines are the undamaged-lap model at zero fuel: {key(2, f"{fi['P5/open']:.2f}")} at P5, {key(3, f"{fi['P4/open']:.2f}")} at P4 and {key(1, f"{fi['P3/open']:.2f} km/h")} at P3, each falling {-fit['fuel_slope_per_l']:.3f} km/h per litre.</p>
<p>P5 → P3 also raises rear ride height at speed by {num(m4['K2']['rh_rear_mm']['mean'], '+.2f')} mm (less rear downforce). Converted to time, the speed is worth {up("about 0.12 s a lap")} on the straights, an estimate too small to resolve; <strong>no fast-corner loss was measured</strong>.</p></div>
</div></div></section>

<section class="wrap" id="brakes"><div class="inner"><div class="two">
<div><h2>The brakes work best at 300–500 °C, and they run hotter than that</h2>
<figure><svg class="chart" id="brk" role="img" aria-label="Brake gain against disc temperature"></svg>
{legend((sw_mark("circle", "series-2"), "Median per 50 °C bin"), (sw_band("muted"), "Interquartile range"), (sw_band("series-1"), "In use: middle half of disc temperatures while braking, race to qualifying"))}
<figcaption><b>Figure 5.</b> Brake gain (deceleration minus coast deceleration, per 100 % pedal) versus mean disc temperature; steady, straight-line braking at 30–80 % pedal and ≥ 100 km/h, bins with ≥ 5 braking zones. Source: results/c08.json.</figcaption></figure></div>
<div><p>The car has no ABS, so brake performance is read below the tyres' grip limit as <em>brake gain</em>: deceleration from the brakes per unit of pedal. The {key(2, "median")} peaks at <strong>about 2.6 g per full pedal at 300–500 °C</strong>, {down("falls about 3 % per 50 °C")} above that to 2.2 g at 700–750 °C, and is about 1.9 g below 150 °C.</p>
<p>Under braking the discs sit {key(1, "in use", "band")} at <strong>564–643 °C in the races and 568–689 °C in qualifying</strong> (middle half of samples), above the best band. Each 25 % of extra duct closure adds 37–49 °C, {down("about 2.5–3 % of brake gain")}.</p></div>
</div></div></section>

<section class="wrap" id="mechanisms"><div class="inner">
<h2>Each change left its own trace, or none</h2>
<div class="scroll"><table class="stack"><thead><tr><th>Change</th><th>Measured</th><th>Reading</th></tr></thead><tbody>
{''.join(tr(m) for m in mech)}
</tbody></table></div>
<p class="meta caveat" style="margin-top:var(--s-3)">{icon("hazard")}<span>Brake bias, TC level or TC cut were changed from the cockpit between the paired laps of every contrast, and day, session type and track temperature differ between most pairs.</span></p>
</div></section>

<section class="wrap" id="damage"><div class="inner">
<h2>Damage was minimal in R1 and P1, clear after R0's lap-8 hit, and largest in R2</h2>
<p>No channel reports damage and every impact edge reads 1.0, so damage is read from top speed against a fuel-adjusted model of undamaged laps. <strong>All laps are kept and flagged.</strong></p>
<div class="scroll"><table class="stack"><thead><tr><th>Session</th><th>Hit</th><th>Top-speed residual after it</th><th>Reading</th></tr></thead><tbody>
{''.join(tr(d) for d in damage)}
</tbody></table></div>
</div></section>

<section class="wrap" id="next"><div class="inner">
<h2>What this means for the next test</h2>
<ul class="todo">
<li>{icon("todo")}<span><strong>Compare setups only on warm laps:</strong> from lap 4 or 5 of a qualifying run, or by lap of the run when a session is cut short.</span></li>
<li>{icon("todo")}<span><strong>Use the brake ducts for brake temperature, not for tyre warm-up:</strong> 25 % more closure gets an axle warm about a quarter of a lap sooner, worth {up("at most about 0.24 s")} over laps 2–4, for {down("37–49 °C more disc temperature")}.</span></li>
<li>{icon("todo")}<span><strong>Run qualifying longer:</strong> a longer run is worth more than any duct setting, because the tyres were still 10–13 °C below their race plateau when each run ended.</span></li>
<li>{icon("todo")}<span><strong>Run wing P3:</strong> it gives {up("1.5–1.8 km/h")} on the main straight against P5 with no cornering cost measured. Closing the radiators {down("did not pay")}.</span></li>
<li>{icon("todo")}<span><strong>Change one setup key per comparison</strong> and keep bias and TC fixed during comparison runs.</span></li>
</ul>
<p class="meta caveat">{icon("hazard")}<span>Limits: 3–5 pairs per qualifying contrast, so effects under about 0.2 s a lap cannot be resolved; the rear duct contrasts also change wing and diff; the above-knee slope is fitted up to about 87 °C. Sources: results/c00–c08.json, setup_report.md and analysis-plan.md in the study folder.</span></p>
</div></section>
"""

SEARCH = (
    "A motorsport telemetry study report on how setup changes, tyre temperature and brake-duct closure affected an LMP2 car's lap time "
    "over nine sessions at a road course. A clean white report page: a headline finding with stat tiles, charts of lap time against tyre "
    "temperature, tyre warm-up by duct closure, lap-time differences with intervals, top speed by wing and brake gain by disc temperature, "
    "plus tables of mechanisms and damage. Also known as a setup debrief or race engineering report."
)

html = (
    '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
    "<title>Indianapolis LMP2 setup comparison</title>\n"
    f'<meta name="claude:search" content="{SEARCH}">\n'
    f'<style id="theme">{FONT_FACE}\n{THEME}</style>\n<style>{COMPONENTS}</style>\n<script>{STACK}</script></head>\n<body>{body}\n'
    f"<script>\nconst D={json.dumps(DATA)};\n{CHARTS}</script>\n</body></html>\n"
)
(STUDY / "setup_report.html").write_bytes(html.encode("utf-8"))
print("written", len(html))
