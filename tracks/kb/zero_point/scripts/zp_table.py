#!/usr/bin/env python3
"""Table and figure of the zero-point reading (kb lead batch 78, decision 0090 item 5).

Panel (a): hit counts of the INSPIRE queries of queries.tsv, read from the stored answers
kb-data/meta/inspire/query/*.json (written by harness/bin/nrpic-fetch-arxiv --inspire-query; matched by
their 'query' field), with how many of the first 25 were in the corpus before and how many were fetched now.

Panel (b): a parametric estimate [JUDGEMENT, not from any paper] of the share of the zero-point energy of
the populated modes in the expansion, R = rho_zp / (3 H^2 M_p^2), for a massless field with every mode up to
k_UV = sigma a H in its vacuum: rho_zp = int d^3k/(2pi)^3 k/2 = (sigma a H)^4/(16 pi^2) per comoving volume
a^4, so R = sigma^4 (H/M_p)^2 / (48 pi^2). Lines for H/M_p = 1e-6, 1e-5, 1e-4; markers at the cut-offs
the papers state (sigma = 4 and 4.5, arXiv:2502.06783 main_V2PRD.tex L590, L691) or that follow from their
stated band (2410.23942 main.tex L478-480: 45 k_ref with k_ref = a_ref H_ref at N = 0, start N = -2, so
sigma ~ 45 e^2 if H is constant; 2506.11797 main.tex L481-484: k_UV = 2 sqrt(3) N_pts / L with L ~ 1/(aH),
N_pts = 128, sigma ~ 443). The sigma of the stated bands are derived here, labelled so in the figure.
No network; the stored answers are data and are only parsed.
"""
import argparse, glob, json, math, os, sqlite3, sys

FAMILY = {"z": "(z) zero-point / vacuum energy, lattice", "n": "(n) numerical relativity with vacuum"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", required=True)
    ap.add_argument("--store", required=True)
    ap.add_argument("--snapshot", required=True, help="corpus snapshot (read-only) for 'in corpus'")
    ap.add_argument("--fetched", default="", help="comma list of ids fetched in this session")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for line in open(a.queries, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        qid, fam, q = line.rstrip("\n").split("\t")
        rows.append({"qid": qid, "family": fam, "query": q})
    answers = {}
    for p in sorted(glob.glob(os.path.join(a.store, "*.json"))):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and "query" in d:
            answers[d["query"]] = (p, d)
    con = sqlite3.connect(f"file:{a.snapshot}?mode=ro", uri=True)
    corpus = {r[0] for r in con.execute("select paper_id from papers")}
    fetched = set(x for x in a.fetched.split(",") if x)
    out = []
    for r in rows:
        p, d = answers.get(r["query"], (None, None))
        if d is None:
            out.append({**r, "status": "missing"}); continue
        ids = []
        for h in d.get("hits", []):
            m = h.get("metadata", h)
            ev = m.get("arxiv_eprints") or []
            ids.append(ev[0]["value"] if ev else "-")
        out.append({**r, "status": d.get("status"), "fetched_utc": d.get("fetched_utc"),
                    "file": os.path.basename(p), "sha256": d.get("sha256"),
                    "hits_total": d.get("hits_total"), "returned": len(ids),
                    "in_corpus_before": sum(i in corpus for i in ids),
                    "fetched_now": sum(i in fetched for i in ids),
                    "ids": ids})
    with open(os.path.join(a.out, "query_table.json"), "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(a.out, "query_table.tsv"), "w") as f:
        f.write("qid\tfamily\thits_total\treturned\tin_corpus_before\tfetched_now\tfetched_utc\tfile\tquery\n")
        for o in out:
            f.write(f"{o['qid']}\t{o['family']}\t{o.get('hits_total')}\t{o.get('returned')}\t"
                    f"{o.get('in_corpus_before')}\t{o.get('fetched_now')}\t{o.get('fetched_utc')}\t"
                    f"{o.get('file')}\t{o['query']}\n")
    # the parametric estimate of panel (b)
    marks = [  # (sigma, label, stated?)
        (4.0, "2502.06783 $\\sigma=4$, 4.5", True),
        (4.5, "", True),
        (45.0 * math.e ** 2, "2410.23942 (derived)", False),
        (2.0 * math.sqrt(3.0) * 128.0, "2506.11797 $N=128$ (derived)", False),
    ]
    hm = [1e-6, 1e-5, 1e-4]
    est = {"formula": "R = sigma^4 (H/M_p)^2 / (48 pi^2)",
           "marks": [{"sigma": s, "label": l, "stated": st,
                      "R": {str(h): s ** 4 * h ** 2 / (48 * math.pi ** 2) for h in hm}} for s, l, st in marks]}
    with open(os.path.join(a.out, "zp_estimate.json"), "w") as f:
        json.dump(est, f, indent=1)
    # figure
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    P = figstyle.PAL
    col = {"z": P["blue"], "n": P["red"]}
    fig, axs = plt.subplots(1, 2, figsize=(figstyle.FULL_WIDTH, 3.4), gridspec_kw={"width_ratios": [1, 1.25]})
    fig.subplots_adjust(bottom=0.30, wspace=0.32)
    ax = axs[0]
    ys = list(range(len(out)))[::-1]
    for y, o in zip(ys, out):
        h = o.get("hits_total") or 0
        ax.barh(y, max(h, 0.5), color=col[o["family"]], alpha=0.85 if h else 0.3)
        ax.text(max(h, 0.5) * 1.15, y, f"{h} ({o.get('in_corpus_before', 0)}c, {o.get('fetched_now', 0)}f)",
                va="center", fontsize=6)
    ax.set_xscale("log"); ax.set_xlim(0.4, 3e4)
    ax.set_yticks(ys); ax.set_yticklabels([o["qid"] for o in out], fontsize=7)
    ax.set_xlabel("hits (0 drawn at 0.5); c: in corpus, f: fetched")
    ax.set_title("(a) INSPIRE queries", fontsize=9)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=col[f], label=l) for f, l in FAMILY.items()], fontsize=6,
               loc="lower left", ncol=2, frameon=False)
    ax = axs[1]
    sig = [10 ** (x / 50.0) for x in range(0, 176)]
    for h, c in zip(hm, [P["blue"], P["red"], P["green"]]):
        ax.plot(sig, [s ** 4 * h ** 2 / (48 * math.pi ** 2) for s in sig], color=c,
                label=f"$H/M_p=10^{{{int(round(math.log10(h)))}}}$")
    for s, l, st in marks:
        ax.axvline(s, color="0.3", ls="-" if st else "--", lw=0.8)
        ax.text(s * 1.08, 3e-17, l, rotation=90, fontsize=6, va="bottom")
    ax.axhline(8.2e-3 * 2, color="0.5", ls=":", lw=0.8)
    ax.text(40, 8.2e-3 * 2 * 2.5, "ours at 512 cells (extrap.), $2\\,\\delta K_0/K_0$", fontsize=6)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(1, 3000); ax.set_ylim(1e-17, 10)
    ax.set_xlabel("$\\sigma = k_{\\rm UV}/(aH)$ of the populated band")
    ax.set_ylabel("$R=\\rho_{\\rm zp}/(3H^2M_p^2)$ (estimate)")
    ax.set_title("(b) zero-point share, continuum estimate", fontsize=9)
    ax.legend(fontsize=6, loc="upper left", frameon=False)
    figstyle.save(fig, os.path.join(a.out, "fig_zero_point"))
    print(json.dumps({"queries": len(out), "missing": sum(o["status"] == "missing" for o in out),
                      "zero_hit": [o["qid"] for o in out if o.get("hits_total") == 0],
                      "R_at_marks_Hm1e-5": [round(m["R"]["1e-05"], 6) for m in est["marks"]]}))


if __name__ == "__main__":
    main()
