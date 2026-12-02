"""Schematic: stage timeline of Track E, state of 2026-12-01 (wave 3, batch 56).

Gates and indicative times: spec/scope/SCOPE.md section 10 (charter 9.2). State of each gate
(coord/GATES.md): G0 passed 2026-11-20 (continue to G1 and G2); G1 passed with reservations
2026-11-21; G2 (the ultra-slow-roll case against the criteria of SCOPE 4c) passed with
reservations 2026-11-24, one criterion failed on record; the tensor addendum G2T (release
core-v0.11) passed with reservations for the first-order capability only 2026-12-01 (decision
0065); G3 (tail statistics against one-patch delta N) passed with reservations for a narrowed
claim 2026-12-01 (decision 0066: a null result of stated precision; the variance excluded); G4
ahead (the list of decision 0066 item 4). Gate positions are evenly spaced; the labels give the
dates of the passes and the indicative time of G4. No data are read.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paperfig as pf  # noqa: E402

STEM = "schem_timeline"
W, H = 30.0, 12.8
PASSED, NOW, AHEAD = pf.GREEN_DARK, pf.SLATE, pf.RED
GATES = [
    ("G0 feasibility", "20 Nov 2026", PASSED,
     "specification, code base,\ncost; passed: continue\nto G1 and G2"),
    ("G1 slow roll", "21 Nov 2026", PASSED,
     "spectrum, freezing and\nconstraints met as ruled;\npassed with reservations"),
    ("G2 ultra-slow roll", "24 Nov 2026", PASSED,
     "eight of nine criteria met;\none failure on record;\npassed with reservations"),
    ("G3 tail statistics", "1 Dec 2026", PASSED,
     "tail shape against delta N:\nnull result of stated\nprecision; variance excluded"),
    ("G4 paper", "month 12", AHEAD,
     "variance steps or left\nout; second band; seeds;\ncompaction function"),
]


def main():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")
    for i, a in enumerate(sys.argv):
        if a == "--out" and i + 1 < len(sys.argv):
            out = sys.argv[i + 1]
    os.makedirs(out, exist_ok=True)
    fig, ax = pf.canvas(W, H, scale=0.24)
    y0 = 5.4
    pf.timeline(ax, 0.3, 29.7, y0, color=pf.GREEN_DARK, lw=2.2, fade_in=True, head=9)
    xs = [3.2, 9.2, 15.2, 21.2, 27.0]
    for x, (title, when, col, body) in zip(xs, GATES):
        ax.add_patch(pf.Circle((x, y0), 0.32, fc=col, ec=pf.WHITE, lw=1.0, zorder=7))
        pf.text(ax, x, y0 - 0.85, when, size=7.5, color=pf.ROSE, italic=True)
        cw = 5.5
        pf.callout(ax, x - cw / 2 + 0.1, 6.5, cw, 3.7, title, body, bar=col, size=7.0,
                   title_size=8.0, band=0.8)
        pf.line(ax, (x, y0 + 0.35), (x, 6.5), color=pf.GREY_LINE)
    pf.text(ax, 0.9, 11.75, "now: 1 December 2026; G0 to G3 passed (G1 to G3 with reservations); tensor addendum G2T "
            "passed for the first-order capability", 
            size=7.5, ha="left", italic=True)
    ax.add_patch(pf.Circle((18.2, y0), 0.2, fc=PASSED, ec=pf.WHITE, lw=0.8, zorder=7))
    pf.text(ax, 18.2, y0 - 0.85, "G2T tensors, 1 Dec", size=7.0, color=pf.ROSE, italic=True)
    xn = 24.1
    ax.add_patch(pf.Polygon([(xn - 0.2, 5.95), (xn + 0.2, 5.95), (xn, 5.65)], closed=True,
                            fc=pf.RED, ec="none", zorder=8))
    pf.text(ax, xn, 6.25, "now", size=7.0, color=pf.RED)
    needs = [
        (3.6, 8.8, "done: slow-roll ladder,\nindependent check,\ngate review"),
        (9.6, 14.8, "done: release runs at\nthree amplitudes, 320 cells,\nwindow scan, fresh check"),
        (15.6, 20.8, "done: 128 mirrored pairs,\none-patch reference, fresh\ncheck; tensors (G2T)"),
        (21.6, 26.6, "mesh set queued; reference\nat smaller windows; second\nband; manuscript"),
    ]
    for x0, x1, txt in needs:
        pf.brace(ax, x0, x1, 3.75, "", below=True)
        pf.text(ax, 0.5 * (x0 + x1), 2.15, txt, size=7.0, color=pf.ROSE)
    pf.text(ax, 0.6, 0.45, "needs between gates", size=7.5, italic=True, ha="left")
    pf.panel(ax, 17.6, 0.12, 11.8, 0.9, radius=0.35, fill=pf.CREAM_LEG)
    for x0, col, lab in ((18.0, PASSED, "passed"), (21.6, NOW, "in progress"),
                         (26.0, AHEAD, "ahead")):
        ax.add_patch(pf.Circle((x0 + 0.3, 0.57), 0.25, fc=col, ec="none", zorder=4))
        pf.text(ax, x0 + 0.8, 0.57, lab, size=7.5, bold=True, ha="left")
    pf.save(fig, os.path.join(out, STEM))
    fig.savefig(os.path.join(out, STEM + ".pdf"))   # vector copy for the note (small file)


if __name__ == "__main__":
    main()
