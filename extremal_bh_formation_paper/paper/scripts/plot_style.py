"""Publication plot style based on Guo, Stone, Quataert & Springel (2025), ApJ 987, 202."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.axes_grid1 import make_axes_locatable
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
    "axes.titlesize": 11.0,
    "axes.labelsize": 10,
    "legend.fontsize": 8.5,
    "xtick.labelsize": 9.0,
    "ytick.labelsize": 9.0,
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
    "purple": "#7B3294",
    "teal": "#008080",
    "navy": "#1B365D",
    "slate": "#4F5D75",
}

MASK_LINE = dict(color="grey", lw=1.3, alpha=0.45)
REF_LINE = dict(color="k", lw=1.3, ls="-")
GUIDE = dict(color="k", lw=1.1, ls="--")


def use_style():
    mpl.rcParams.update(RC)


def truncate_cmap(name, lo=0.0, hi=1.0, n=256):
    cmap = plt.get_cmap(name)
    return LinearSegmentedColormap.from_list(
        f"trunc({name},{lo:.2f},{hi:.2f})", cmap(np.linspace(lo, hi, n))
    )


def inch_axes(fig, x0, y0, w, h):
    """Place an Axes in exact inches from the bottom-left corner of fig."""
    fig_w, fig_h = fig.get_size_inches()
    return fig.add_axes([x0 / fig_w, y0 / fig_h, w / fig_w, h / fig_h])


def make_grid2x2_fig(
    fig_w=8.0,
    fig_h=5.4,
    left=0.72,
    right_pad=0.18,
    gap_x=0.82,
    bottom=0.52,
    top_pad=0.34,
    gap_y=0.78,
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


def slice_ticks(ax, half, show_x=True, show_y=True):
    """Ticks at -half/2, 0, +half/2 so labels never collide at touching panel edges."""
    t = [-half / 2.0, 0.0, half / 2.0]
    ax.set_xticks(t)
    ax.set_yticks(t)
    if not show_x:
        ax.xaxis.set_major_formatter(mpl.ticker.NullFormatter())
    if not show_y:
        ax.yaxis.set_major_formatter(mpl.ticker.NullFormatter())


def side_colorbar(fig, ax, im, label, size="4%", pad=0.04):
    """Thin colorbar attached cleanly to a panel."""
    cax = make_axes_locatable(ax).append_axes("right", size=size, pad=pad)
    return fig.colorbar(im, cax=cax, label=label)


def no_minor_labels(ax, axis="y"):
    """Suppress dense matplotlib minor tick labels on logarithmic axes."""
    getattr(ax, f"{axis}axis").set_minor_formatter(mpl.ticker.NullFormatter())


def clean_log_axis(ax, axis="y"):
    """Ensure log axes have clean decade major ticks without colliding minor labels."""
    loc = mpl.ticker.LogLocator(base=10.0, numticks=10)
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
