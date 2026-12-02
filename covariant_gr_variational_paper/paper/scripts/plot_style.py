"""Publication plot style based on Guo, Stone, Quataert & Springel (2025), ApJ 987, 202."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

RC = {
    "font.family": "serif",
    "font.serif": [
        "DejaVu Serif",
        "Bitstream Vera Serif",
        "Computer Modern Roman",
        "Times New Roman",
        "serif",
    ],
    "mathtext.fontset": "dejavuserif",
    "text.usetex": False,
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.labelsize": 10,
    "legend.fontsize": 8.5,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "xtick.top": True,
    "ytick.right": True,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.minor.visible": True,
    "ytick.minor.visible": True,
    "xtick.major.size": 3.5,
    "ytick.major.size": 3.5,
    "xtick.minor.size": 2.0,
    "ytick.minor.size": 2.0,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.minor.width": 0.6,
    "ytick.minor.width": 0.6,
    "axes.linewidth": 0.8,
    "axes.grid": False,
    "lines.linewidth": 1.5,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
    "pdf.fonttype": 3,
}

PAL = {
    "blue": "#3369E8",
    "red": "#EA4335",
    "yellow": "#FBBC05",
    "green": "#009925",
    "orange": "#FF7F0E",
}

MASK_LINE = dict(color="grey", lw=1.3, alpha=0.45)
REF_LINE = dict(color="k", lw=1.4, ls="-")
GUIDE = dict(color="k", lw=1.2, ls="--")


def use_style():
    mpl.rcParams.update(RC)


def inch_axes(fig, x0, y0, w, h):
    """Place an Axes in exact inches from the bottom-left corner of fig."""
    fig_w, fig_h = fig.get_size_inches()
    return fig.add_axes([x0 / fig_w, y0 / fig_h, w / fig_w, h / fig_h])


def make_row3_fig(fig_w=8.0, fig_h=3.02, left=0.68, right_pad=0.18, gap_x=0.78, bottom=0.52, top_pad=0.36):
    """Create a 1x3 full-width figure with generous explicit inch margins."""
    use_style()
    fig = plt.figure(figsize=(fig_w, fig_h))
    usable_w = fig_w - left - right_pad - 2.0 * gap_x
    w = usable_w / 3.0
    h = fig_h - bottom - top_pad
    axes = [inch_axes(fig, left + j * (w + gap_x), bottom, w, h) for j in range(3)]
    return fig, axes


def make_grid2x2_fig(
    fig_w=8.0,
    fig_h=5.54,
    left=0.74,
    right_pad=0.16,
    gap_x=0.84,
    bottom=0.52,
    top_pad=0.35,
    gap_y=0.88,
):
    """Create a 2x2 full-width figure with generous explicit inch margins."""
    use_style()
    fig = plt.figure(figsize=(fig_w, fig_h))
    usable_w = fig_w - left - right_pad - gap_x
    w = usable_w / 2.0
    usable_h = fig_h - bottom - top_pad - gap_y
    h = usable_h / 2.0
    axes = np.empty((2, 2), dtype=object)
    for row in range(2):
        y0 = bottom + (1 - row) * (h + gap_y)
        for col in range(2):
            x0 = left + col * (w + gap_x)
            axes[row, col] = inch_axes(fig, x0, y0, w, h)
    return fig, axes


def no_minor_labels(ax, axis="y"):
    """Suppress dense matplotlib minor tick labels on logarithmic axes."""
    getattr(ax, f"{axis}axis").set_minor_formatter(mpl.ticker.NullFormatter())


def clean_log_axis(ax, axis="y", step=2):
    """Ensure log axes have crisp decade ticks without colliding labels."""
    loc = mpl.ticker.LogLocator(base=10.0, numticks=12)
    getattr(ax, f"{axis}axis").set_major_locator(loc)
    no_minor_labels(ax, axis=axis)


def save_pub_figure(fig, stem):
    """Save exact-figsize vector PDF and 300-dpi PNG into ../figures/."""
    fig_dir = Path(__file__).resolve().parent.parent / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = fig_dir / f"{stem}.pdf"
    png_path = fig_dir / f"{stem}.png"
    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)
    print(f"Saved {pdf_path} and {png_path}")
