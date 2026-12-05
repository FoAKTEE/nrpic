#!/usr/bin/env python3
"""Lead of E, batch 77: statistics of the U1 set from the committed check256 summary (no dumps read).

U1 set (check256 CHECK.md section 4 item 1): all classes with |n|^2 <= 40, and the axis and body classes with
40 < |n|^2 <= 1024. Input: future/round1/check256/results/check256_summary_<run>.json (rows per class-shell with
the 256^3 even/odd powers tt_E, tt_O, the 128^3 powers tt_one (s = 1), tt_half (s = 1/2), the 128^3 amplitude-pair
parts tt_A = P(4h(1/2) - h(1)), tt_B = P(2(h(1) - 2h(1/2))) and the median signed per-vector cosine cosOA_med of
O256 against A128).

With h(s) = sum_k s^k h_k, A128 = h1 - h3/2 - 3 h4/4 - 7 h5/8 and O256 = h1 + h3 + h5 (each on its own mesh): only the
first order enters A128 with a positive coefficient. The size of the fourth-order part at 128^3 is bounded from the
even-dominated ratio P(h(1/2))/P(h(1)) = (1/16)(1 - 1.5 h4/h2 + ...) on shells where h2 dominates: |h4/h2| <= |1 - 16 R|/1.5.
Printed: per row and summary statistics (median, max) of 0.75 |h4| / |A128| (the share of A128 the fourth order could
carry), the signed cosine, the mesh ratio A128/O256 and O256/E256; a figure of the three against |n|.
"""
import argparse
import json
import math
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d = json.load(open(a.summary))
    rows = d["rows_n2_le_1024"]
    u1 = [x for x in rows if x["n2"] <= 40 or x["cls"] in ("axis", "body")]
    res = []
    for x in u1:
        R16 = 16.0 * x["tt_half"] / x["tt_one"]
        h4_over_h2 = abs(1.0 - R16) / 1.5
        share = 0.75 * h4_over_h2 * math.sqrt(x["tt_B"]) / math.sqrt(x["tt_A"])
        res.append(dict(n2=x["n2"], cls=x["cls"], absn=math.sqrt(x["n2"]), R16_128=R16, h4_share_of_A128=share,
                        cos_O256_A128=x["cosOA_med"], A128_over_O256=x["tt_A"] / x["tt_O"],
                        O256_over_E256=x["tt_O"] / x["tt_E"]))

    def stats(key):
        v = [r[key] for r in res]
        return dict(min=min(v), median=st.median(v), max=max(v))

    summ = dict(n_rows=len(res), h4_share=stats("h4_share_of_A128"),
                frac_h4_share_le_0p3=sum(r["h4_share_of_A128"] <= 0.3 for r in res) / len(res),
                cos=stats("cos_O256_A128"), n_cos_below_0p96=sum(r["cos_O256_A128"] < 0.96 for r in res),
                A128_over_O256=stats("A128_over_O256"), O256_over_E256=stats("O256_over_E256"),
                summary_file=a.summary)
    json.dump(dict(summary=summ, rows=res), open(out / "u1_stats.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    mk = dict(axis="^", body="D", face="s", generic="o")
    for c in mk:
        s = [r for r in res if r["cls"] == c]
        if not s:
            continue
        n = [r["absn"] for r in s]
        ax[0].semilogy(n, [r["h4_share_of_A128"] for r in s], mk[c], ms=4, label=c)
        ax[1].plot(n, [r["cos_O256_A128"] for r in s], mk[c], ms=4, label=c)
        ax[2].semilogy(n, [r["A128_over_O256"] for r in s], mk[c], ms=4, label=c)
    ax[0].axhline(1.0, color="k", lw=0.8)
    ax[0].set_ylabel(r"$0.75|h_4|/|A_{128}|$ (bound)")
    ax[1].set_ylabel(r"signed cosine $O_{256}$ vs $A_{128}$")
    ax[1].axhline(0.0, color="k", lw=0.8)
    ax[1].set_ylim(-1.05, 1.05)
    ax[2].set_ylabel(r"$P(A_{128})/P(O_{256})$")
    for k in (1.0, 4.0):
        ax[2].axhline(k, color="k", lw=0.6, ls="--")
    for x in ax:
        x.set_xlabel(r"$|n|$")
    ax[0].legend(fontsize=8)
    ax[0].set_title("fourth order inside A128 (bound)")
    ax[1].set_title("sign of the odd part across meshes")
    ax[2].set_title("mesh ratio on the U1 set")
    fig.tight_layout()
    fig.savefig(out / "fig_u1_stats.png", dpi=130)


if __name__ == "__main__":
    main()
