"""Schematic: the parameter space of Track E's tail statistics at gate G3 (state 2026-12-01).

Sketch of the parameter space asked for by the G3 checklist (item C9). No data are read; every
placement is a statement of the package, with its source:
- production: 128 mirrored pairs of 128^3 boxes of the inflection (USR) scenario, band |n| <= 32,
  tails judged at nu = 3 and 4 of the own width, 4.5 and 5 reported only (spec/scope/SCOPE.md 4d,
  4d.9; stage/G3/GATE_REVIEW.md sections 0 and 3; decision 0066 item 1);
- 160^3 at the same band: the resolution reading G3-R (run E-20261126-120438-9d48377), the fresh
  verifier's mesh check of seed 20262000 (E-20261201-233212-8685893) and the gate reviewer's tail
  check at the same points, counts beyond 4 and 4.5 (E-20261202-002606-2942d7c, review R7);
- paired mesh set 128/160/192 of four seeds, queued (q0152-q0154, g3/JOURNAL.md entry-24);
- 256^3 with band |n| <= 64: the G2 release ladder; for tails a second band named for G4 by the
  review (section 6, item 4);
- beyond nu = 4 and the black-hole abundance: the compaction function (review section 6, item 7).
Held fixed at G3 (review section 0): one scenario, the code's window sigma = 1 against 0.01 in the
reference, geodesic slicing, reading at N_f = N* + 10, end surface N* + 15, release core-v0.7, level
0 (level 2 on 16 pairs as a sensitivity).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paperfig as pf  # noqa: E402

STEM = "schem_params"
W, H = 30.0, 13.6
SIGNED, CHECK, QUEUED, AHEAD = pf.GREEN_DARK, pf.SLATE, pf.OLIVE, pf.RED

# plane: x = threshold nu (own width) from 0 to 5.5, y = rows of mesh and band
X0, X1 = 4.6, 18.4           # canvas x of nu = 0 and nu = 5.5
NU_MAX = 5.5


def xnu(nu):
    return X0 + (X1 - X0) * nu / NU_MAX


ROWS = [  # (y, label line 1, label line 2)
    (10.6, r"$128^3$, $|n| \leq 32$", "128 mirrored pairs"),
    (8.4, r"$160^3$, $|n| \leq 32$", "same random numbers"),
    (6.2, r"$192^3$, $|n| \leq 32$", "paired mesh set"),
    (4.0, r"$256^3$, $|n| \leq 64$", "second band"),
]


def bar(ax, nu0, nu1, y, fill, label, dashed=False, size=6.8):
    x0, x1 = xnu(nu0), xnu(nu1)
    pf.rbox(ax, x0, y - 0.42, x1 - x0, 0.84, fill=fill, edge=fill if not dashed else pf.INK,
            dashed=dashed, radius=0.2, z=3, alpha=1.0 if not dashed else 0.35)
    pf.text(ax, 0.5 * (x0 + x1), y, label, size=size, color=pf.WHITE if not dashed else pf.INK, bold=False)


def main():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    for i, a in enumerate(sys.argv):
        if a == "--out" and i + 1 < len(sys.argv):
            out = sys.argv[i + 1]
    os.makedirs(out, exist_ok=True)
    fig, ax = pf.canvas(W, H, scale=0.24)
    # left panel: the plane
    pf.panel(ax, 0.2, 1.7, 18.9, 11.7, radius=0.9)
    pf.text(ax, 9.65, 12.85, "Mesh, band and threshold", size=9.5, bold=True)
    pf.arrow(ax, (X0, 2.75), (X1 + 0.3, 2.75), lw=1.0, head=7)
    for nu in range(0, 6):
        pf.line(ax, (xnu(nu), 2.6), (xnu(nu), 11.5), color=pf.GREY_LINE, lw=0.6, dashed=True)
        pf.text(ax, xnu(nu), 2.3, f"{nu}", size=7.0)
    pf.text(ax, 0.5 * (X0 + X1), 1.95, r"threshold $\nu$ in units of the own width", size=7.5, italic=True)
    for y, l1, l2 in ROWS:
        pf.text(ax, 0.6, y + 0.22, l1, size=7.2, ha="left", bold=True)
        pf.text(ax, 0.6, y - 0.35, l2, size=6.6, ha="left", italic=True)
    y128, y160, y192, y256 = (r[0] for r in ROWS)
    bar(ax, 0.0, 4.0, y128, SIGNED, "width, skewness, tails judged at 3 and 4 (G3)")
    bar(ax, 4.0, 5.0, y128, SIGNED, "reported", dashed=True)
    bar(ax, 0.0, 4.5, y160, CHECK, "resolution, mesh check, tail at the same points (one seed)")
    bar(ax, 0.0, 4.0, y192, QUEUED, "four seeds, both signs: queued (q0152-q0154)")
    bar(ax, 0.0, 3.0, y256, CHECK, "G2 ladder (no tail reading)")
    bar(ax, 3.0, 5.0, y256, AHEAD, "tails: G4")
    for nu in (3.0, 4.0):
        ax.add_patch(pf.Circle((xnu(nu), y128 + 0.62), 0.17, fc=pf.RED, ec=pf.WHITE, lw=0.6, zorder=6))
    pf.text(ax, xnu(3.5), y128 + 1.05, "judged items", size=6.6, color=pf.RED, italic=True)
    # right panel: what is held fixed, and what lies beyond
    pf.panel(ax, 19.5, 1.7, 10.3, 11.7, radius=0.9)
    pf.text(ax, 24.65, 12.85, "Held fixed at G3", size=9.5, bold=True)
    fixed = [
        "one scenario: inflection potential (ultra-slow roll)",
        r"window $\sigma = 1$ in the code, $0.01$ in the reference",
        "geodesic slicing (a K-driven lapse coincides)",
        r"read at $N_* + 10$, end surface $N_* + 15$",
        "release 0.7, level 0 (level 2: 16 pairs)",
    ]
    y = 11.75
    for s in fixed:
        pf.block(ax, 19.85, y - 0.42, 9.6, 0.84, s, fill=SIGNED, size=6.6, radius=0.18)
        y -= 1.02
    pf.text(ax, 24.65, y - 0.05, "Beyond the gate", size=8.5, bold=True)
    y -= 0.95
    for s in (r"variance: excluded until the three steps",
              r"$\nu > 4$, compaction function, abundance"):
        pf.block(ax, 19.85, y - 0.42, 9.6, 0.84, s, fill=AHEAD, size=6.6, radius=0.18)
        y -= 1.02
    # legend
    pf.panel(ax, 4.2, 0.12, 21.8, 0.95, radius=0.35, fill=pf.CREAM_LEG)
    for x0, col, lab in ((4.6, SIGNED, "signed at G3"), (10.0, CHECK, "check or earlier gate"),
                         (16.4, QUEUED, "queued"), (20.6, AHEAD, "ahead (G4)")):
        pf.rbox(ax, x0, 0.33, 1.1, 0.52, fill=col, edge="none", radius=0.12, z=3)
        pf.text(ax, x0 + 1.4, 0.59, lab, size=7.2, bold=True, ha="left")
    pf.save(fig, os.path.join(out, STEM))
    fig.savefig(os.path.join(out, STEM + ".pdf"))   # vector copy for the note (small file)


if __name__ == "__main__":
    main()
