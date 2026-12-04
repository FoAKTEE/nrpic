"""Card check of the members pi, flow, time of noise_kick_consistent (entry 5 of
tracks/core/JOURNAL-kick-family.md): the clauses K1 to K5 of the card check of the existing
member (../kick_order2/k2b_card.py; journal entries 16 and 22 of JOURNAL-kick-order2.md),
applied member by member.

    python3 kf_card.py <out> --card DIR --proc DIR [DIR ...] [--members pi,flow,time]

For every member m the card labels C_<m>_P, C_<m>_M are read as k2b_card.py's C_BP, C_BM,
with the processor pair B_<m>_P, B_<m>_M as base, B_<m>_{P,M}{u,d} as the two rounding
realisations (step times 1 +- 1e-12) and N_P, N_M as the pair without the option, through
links in <out>/links/<m>/.  Verdicts per member in <out>/<m>/k2b_card.json and the figure
there; <out>/kf_card.json collects them.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kick_order2"))
from k2b_cases import find      # noqa: E402


def link(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.lexists(dst):
        os.symlink(os.path.abspath(src), dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--card", required=True)
    ap.add_argument("--proc", nargs="+", required=True)
    ap.add_argument("--members", default="pi,flow,time")
    ap.add_argument("--card-names", default="C_{m}_P,C_{m}_M",
                    help="names of the card pair (a test may give processor realisations)")
    a = ap.parse_args()
    res = {}
    for m in a.members.split(","):
        base = os.path.join(a.out, "links", m)
        cp, cm = (x.format(m=m) for x in a.card_names.split(","))
        link(find([a.card], cp), os.path.join(base, "card", "C_BP"))
        link(find([a.card], cm), os.path.join(base, "card", "C_BM"))
        for old, new in (("BP", "B_%s_P" % m), ("BM", "B_%s_M" % m), ("BPu", "B_%s_Pu" % m),
                         ("BPd", "B_%s_Pd" % m), ("BMu", "B_%s_Mu" % m), ("BMd", "B_%s_Md" % m),
                         ("BNP", "N_P"), ("BNM", "N_M")):
            link(find(a.proc, new), os.path.join(base, "proc", old))
        out = os.path.join(a.out, m)
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "kick_order2", "k2b_card.py"),
                            out, "--card", os.path.join(base, "card"), "--proc",
                            os.path.join(base, "proc"), "--labels", "C_BP,C_BM"],
                           capture_output=True, text=True)
        print("== member", m)
        print(r.stdout[-2500:])
        if r.returncode != 0:
            print(r.stderr[-2000:])
            raise SystemExit(1)
        j = json.load(open(os.path.join(out, "k2b_card.json")))
        res[m] = dict(K1=j["K1"], K2=j["K2"], K3=j["K3"], K4=j["K4"]["ok"], K5=j["K5"])
    with open(os.path.join(a.out, "kf_card.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
