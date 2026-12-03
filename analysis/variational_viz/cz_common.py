"""Shared Cyclic-Zoom plotting helpers and AthenaK data readers for variational-nrpic analysis.

Follows Guo, Stone, Quataert & Springel (2025), ApJ 987, 202 (arXiv:2504.16802):
- DejaVu Serif text and dejavuserif mathtext (text.usetex=False, pdf.fonttype=3)
- Inward major + minor ticks on all four sides
- Google-style palette (#3369E8, #EA4335, #FBBC05, #009925, #FF7F0E)
- Frameless legends (frameon=False), no panel letters, no bbox/framealpha
- Exact figsize with explicit inch-placed axes (never bbox_inches='tight')
"""
from pathlib import Path
import json
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from mpl_toolkits.axes_grid1 import make_axes_locatable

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
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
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
    "axes.grid.axis": "both",
    "axes.grid.which": "both",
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
    "slate": "#4F5D75",
}

PAL2 = {
    "blue": "#0466C8",
    "sky": "#0496FF",
    "red": "#D00000",
    "orange": "#F48C06",
}

MASK_LINE = dict(color="grey", lw=1.4, alpha=0.45)
REF_LINE = dict(color="k", lw=1.4, ls="-")
GUIDE = dict(color="k", lw=1.2, ls="--")


def use_style():
    mpl.rcParams.update(RC)


def truncate_cmap(name, lo=0.2, hi=1.0, n=256):
    cmap = plt.get_cmap(name)
    return LinearSegmentedColormap.from_list(
        f"trunc({name},{lo:.2f},{hi:.2f})", cmap(np.linspace(lo, hi, n))
    )


def inch_axes(fig, x0, y0, w, h):
    """Place an Axes in exact inches from the bottom-left corner of fig."""
    fig_w, fig_h = fig.get_size_inches()
    return fig.add_axes([x0 / fig_w, y0 / fig_h, w / fig_w, h / fig_h])


def make_row2_fig(
    fig_w=8.0,
    fig_h=3.25,
    left=0.72,
    right_pad=0.20,
    gap_x=0.84,
    bottom=0.52,
    top_pad=0.34,
):
    use_style()
    fig = plt.figure(figsize=(fig_w, fig_h))
    w = (fig_w - left - right_pad - gap_x) / 2.0
    h = fig_h - bottom - top_pad
    axes = [inch_axes(fig, left + j * (w + gap_x), bottom, w, h) for j in range(2)]
    return fig, axes


def make_row3_fig(
    fig_w=8.0,
    fig_h=3.05,
    left=0.68,
    right_pad=0.18,
    gap_x=0.76,
    bottom=0.52,
    top_pad=0.35,
):
    use_style()
    fig = plt.figure(figsize=(fig_w, fig_h))
    w = (fig_w - left - right_pad - 2.0 * gap_x) / 3.0
    h = fig_h - bottom - top_pad
    axes = [inch_axes(fig, left + j * (w + gap_x), bottom, w, h) for j in range(3)]
    return fig, axes


def make_grid2x2_fig(
    fig_w=8.0,
    fig_h=5.40,
    left=0.74,
    right_pad=0.20,
    gap_x=0.84,
    bottom=0.52,
    top_pad=0.34,
    gap_y=0.76,
):
    use_style()
    fig = plt.figure(figsize=(fig_w, fig_h))
    w = (fig_w - left - right_pad - gap_x) / 2.0
    h = (fig_h - bottom - top_pad - gap_y) / 2.0
    axes = np.empty((2, 2), dtype=object)
    for row in range(2):
        y0 = bottom + (1 - row) * (h + gap_y)
        for col in range(2):
            x0 = left + col * (w + gap_x)
            axes[row, col] = inch_axes(fig, x0, y0, w, h)
    return fig, axes


def no_minor_labels(ax, axis="y"):
    getattr(ax, f"{axis}axis").set_minor_formatter(mpl.ticker.NullFormatter())


def clean_log_axis(ax, axis="y", numticks=10):
    loc = mpl.ticker.LogLocator(base=10.0, numticks=numticks)
    getattr(ax, f"{axis}axis").set_major_locator(loc)
    no_minor_labels(ax, axis=axis)


def disable_minor_x(ax):
    ax.tick_params(axis="x", which="minor", bottom=False, top=False)


def slice_ticks(ax, half, show_x=True, show_y=True):
    t = [-half / 2.0, 0.0, half / 2.0]
    ax.set_xticks(t)
    ax.set_yticks(t)
    if not show_x:
        ax.xaxis.set_major_formatter(mpl.ticker.NullFormatter())
    if not show_y:
        ax.yaxis.set_major_formatter(mpl.ticker.NullFormatter())


def side_colorbar(fig, ax, im, label, size="4%", pad=0.04):
    cax = make_axes_locatable(ax).append_axes("right", size=size, pad=pad)
    cb = fig.colorbar(im, cax=cax, label=label)
    cb.ax.tick_params(direction="in")
    return cb


def save_fig_pair(fig, out_dir, stem):
    """Save exact-figsize vector PDF and 300-dpi PNG without bbox_inches='tight'."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / f"{stem}.pdf"
    png_path = out_dir / f"{stem}.png"
    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=300)
    plt.close(fig)
    print(f"Saved {pdf_path} and {png_path}")
    return pdf_path, png_path


def read_hst_table(path):
    """Read an AthenaK whitespace-delimited .hst/.txt table into (col_map, data_2d)."""
    path = Path(path)
    col_map = {}
    rows = []
    with open(path, "r") as fp:
        for line in fp:
            s = line.strip()
            if not s:
                continue
            if s.startswith("#"):
                # Parse headers like '# [1]=time [2]=dt' or '# 1:cycle 2:time'
                toks = s.lstrip("#").split()
                for tok in toks:
                    if ":" in tok:
                        idx_s, name = tok.split(":", 1)
                        if idx_s.isdigit():
                            col_map[name] = int(idx_s) - 1
                    elif "=" in tok and tok.startswith("["):
                        left, name = tok.split("=", 1)
                        idx_s = left.strip("[]")
                        if idx_s.isdigit():
                            col_map[name] = int(idx_s) - 1
                continue
            vals = []
            ok = True
            for tok in s.split():
                try:
                    vals.append(float(tok))
                except ValueError:
                    ok = False
                    break
            if ok and vals:
                rows.append(vals)
    if not rows:
        return col_map, np.zeros((0, 0), dtype=np.float64)
    min_cols = min(len(r) for r in rows)
    arr = np.asarray([r[:min_cols] for r in rows], dtype=np.float64)
    return col_map, arr


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"Wrote {path}")
