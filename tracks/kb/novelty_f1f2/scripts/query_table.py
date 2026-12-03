#!/usr/bin/env python3
"""Table and figure of the INSPIRE queries of the F1/F2 novelty search (kb lead batch 74).

Reads tracks/kb/novelty_f1f2/queries.tsv and the stored answers kb-data/meta/inspire/query/*.json
(written by harness/bin/nrpic-fetch-arxiv --inspire-query; matched by their 'query' field), and the
paper ids of a corpus snapshot (read-only). Writes query_table.tsv, query_table.json and
fig_queries.{png,pdf} into --out. No network; the stored answers are data and are only parsed.
"""
import argparse, glob, json, os, sqlite3, sys

FAMILY = {"a": "(a) momentum constraint", "b": "(b) field-momentum noise",
          "c": "(c) lattice initial conditions", "d": "(d) ambiguities beyond leading order",
          "x": "citers (syntax not honoured)"}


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
    # figure
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    P = figstyle.PAL
    col = {"a": P["blue"], "b": P["red"], "c": P["green"], "d": P["orange"], "x": "grey"}
    fig, axs = plt.subplots(1, 2, figsize=(figstyle.FULL_WIDTH, 5.6), gridspec_kw={"width_ratios": [1.3, 1]})
    fig.subplots_adjust(bottom=0.2, wspace=0.08)
    ax = axs[0]
    ys = list(range(len(out)))[::-1]
    for y, o in zip(ys, out):
        h = o.get("hits_total") or 0
        ax.barh(y, max(h, 0.5), color=col[o["family"]], alpha=0.85 if h else 0.3)
        ax.text(max(h, 0.5) * 1.15, y, str(h), va="center", fontsize=7)
    ax.set_xscale("log"); ax.set_xlim(0.4, 1e5)
    ax.set_yticks(ys); ax.set_yticklabels([o["qid"] for o in out], fontsize=7)
    ax.set_xlabel("hits (0 drawn at 0.5)")
    ax.set_title("Queries of the F1/F2 search", fontsize=9)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=col[f], label=l) for f, l in FAMILY.items()], fontsize=7,
               loc="lower center", ncol=3, frameon=False)
    ax = axs[1]
    for y, o in zip(ys, out):
        n = o.get("returned") or 0
        c = o.get("in_corpus_before") or 0
        fn = o.get("fetched_now") or 0
        ax.barh(y, n, color="lightgrey")
        ax.barh(y, c, color=P["blue"])
        ax.barh(y, fn, left=c, color=P["red"])
    ax.set_yticks(ys); ax.set_yticklabels([]); ax.set_xlim(0, 26)
    ax.set_xlabel("of first 25: corpus (blue), fetched (red)")
    ax.set_title("Coverage of the returned hits", fontsize=9)
    figstyle.save(fig, os.path.join(a.out, "fig_queries"))
    print(json.dumps({"queries": len(out), "missing": sum(o["status"] == "missing" for o in out),
                      "zero_hit": [o["qid"] for o in out if o.get("hits_total") == 0]}))


if __name__ == "__main__":
    main()
