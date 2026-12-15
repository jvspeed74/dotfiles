"""Figure style for the ui-design standard: Libre Franklin, the shared palette, page-equivalent text sizes.

Figures are designed for display at 900 px wide (9 in at 100 px/in) and saved at 2x (200 dpi) for sharp screens.
At that display size the text matches pages: title 22 px, subtitle and panel titles 17 px, everything else 15 px.

Use: copy or import this module, call register_fonts() once, then build each figure from styled_figure().
"""

from pathlib import Path

from matplotlib import font_manager
from matplotlib.axes import Axes
from matplotlib.figure import Figure

ASSETS = Path(__file__).resolve().parent

SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300")  # blue, orange, aqua, yellow, pink, green
INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
# DejaVu Sans only draws glyphs Libre Franklin lacks, such as arrows. matplotlib may log "Failed to find font weight
# 600/800 for DejaVu Sans": harmless, it applies to the fallback only.
FONT = ["Libre Franklin", "DejaVu Sans"]

DPI_DESIGN, DPI_SAVE, WIDTH_IN = 100, 200, 9.0


def pt(px: float) -> float:
    """Point size that displays at px pixels when the figure is shown 900 px wide."""
    return px * 72 / DPI_DESIGN


TITLE, SUBTITLE, SMALL = pt(22), pt(17), pt(15)


def register_fonts() -> None:
    """Effect: registers the static Libre Franklin weights (400, 600, 800) with matplotlib's font manager."""
    for ttf in ASSETS.glob("LibreFranklin-*.ttf"):
        font_manager.fontManager.addfont(str(ttf))


def styled_figure(height_in: float, ncols: int = 1) -> tuple[Figure, list[Axes]]:
    figure = Figure(figsize=(WIDTH_IN, height_in), facecolor=SURFACE)
    axes = [figure.add_subplot(1, ncols, i + 1) for i in range(ncols)]
    for ax in axes:
        ax.set_facecolor(SURFACE)
        ax.set_axisbelow(True)
        ax.grid(visible=True, color=GRID, linewidth=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_edgecolor(AXIS)
        ax.tick_params(colors=INK2, labelsize=SMALL, labelfontfamily=FONT[0])
    return figure, axes


def axis_labels(ax: Axes, x: str, y: str) -> None:
    """Quantity and unit on every axis, 15 px semibold in ink."""
    ax.set_xlabel(x, fontsize=SMALL, fontweight=600, color=INK, family=FONT)
    ax.set_ylabel(y, fontsize=SMALL, fontweight=600, color=INK, family=FONT)


def panel_title(ax: Axes, text: str) -> None:
    """Panel title, '(a) Subject', 17 px semibold, left aligned."""
    ax.set_title(text, loc="left", fontsize=SUBTITLE, fontweight=600, color=INK, family=FONT, pad=10)


def frame(figure: Figure, title: str, subtitle: str, footnote: str) -> None:
    """Title (22 px heavy) and subtitle (17 px) at top left; footnote (15 px) at bottom left; axes laid out between."""
    h = float(figure.get_size_inches()[1])
    figure.text(0.012, 1 - 0.14 / h, title, ha="left", va="top", fontsize=TITLE, fontweight=800, color=INK, family=FONT)
    figure.text(0.012, 1 - 0.52 / h, subtitle, ha="left", va="top", fontsize=SUBTITLE, color=INK2, family=FONT)
    lines = footnote.count("\n") + 1
    figure.text(0.012, 0.10 / h, footnote, ha="left", va="bottom", fontsize=SMALL, color=INK2, family=FONT, linespacing=1.4)
    figure.tight_layout(rect=(0, (0.36 + 0.24 * lines) / h, 1, 1 - 0.95 / h))


def legend(target: Axes | Figure, handles: list, title: str | None = None, **placement: object) -> None:
    """Legend at 15 px, no frame, labels in secondary ink, title 15 px semibold in ink.

    Place it below the axes (figure legend with loc and bbox_to_anchor) or in an empty corner; never over data.
    """
    lg = target.legend(handles=handles, title=title, prop={"family": FONT, "size": SMALL}, frameon=False,
                       labelcolor=INK2, **placement)
    if title:
        lg.get_title().set_fontproperties(font_manager.FontProperties(family=FONT, size=SMALL, weight=600))
        lg.get_title().set_color(INK)


def save(figure: Figure, path: Path) -> None:
    """Effect: writes a PNG at 2x; no Software metadata, so the file changes only when its pixels do."""
    figure.savefig(path, dpi=DPI_SAVE, facecolor=SURFACE, metadata={"Software": None})
