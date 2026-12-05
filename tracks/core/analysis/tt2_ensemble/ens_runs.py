"""Members of test R2 of JOURNAL-tt2-ensemble.md: sign pairs of the two stochastic decks
at 32 cells for a list of seeds, release executable core-v0.12 (processors).

    python3 ens_runs.py <out directory> --cores N --tlim T --seeds S1,S2,.. DECK ...

DECK: SR32 or US32 (the cases <DECK>P and <DECK>M of ../tt_second_order/tt2_runs.py, whose
function `run` writes the deck with the lean dump and starts the run).  Each pair lands in
<out>/s<seed>/<DECK>{P,M}/; <out>/s<seed>/runs.json has the arguments of every member (the
form tt2_compare.py and ens_read.py read).
"""
import argparse
import concurrent.futures
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tt_second_order"))
import tt2_runs                                                # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("decks", nargs="+")
    ap.add_argument("--cores", type=int, default=6)
    ap.add_argument("--tlim", type=float, default=2.96)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--exe", default=tt2_runs.EXE)
    a = ap.parse_args()
    jobs = []
    for item in a.seeds.split(","):
        # "<seed>" for every deck, or "<DECK>:<seed>" for one
        deck_of, seed = (item.split(":") + [None])[:2] if ":" in item else (None, item)
        for deck in a.decks:
            if deck_of is not None and deck_of != deck:
                continue
            for sg in ("P", "M"):
                jobs.append((int(seed), deck + sg))

    def one(job):
        seed, name = job
        out = os.path.join(a.out, f"s{seed}")
        os.makedirs(out, exist_ok=True)
        r = tt2_runs.run(name, out, a.exe, [f"job/rng_seed={seed}", f"time/tlim={a.tlim}"])
        r["seed"] = seed
        return r

    with concurrent.futures.ThreadPoolExecutor(max_workers=a.cores) as ex:
        res = list(ex.map(one, jobs))
    by_seed = {}
    for r in res:
        by_seed.setdefault(r["seed"], []).append(r)
    for seed, rs in by_seed.items():
        with open(os.path.join(a.out, f"s{seed}", "runs.json"), "w") as fp:
            json.dump(rs, fp, indent=1)
    with open(os.path.join(a.out, "runs.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for r in res:
        print(r["seed"], r["name"], "exit", r["exit"], "wall", r["wall_s"], "s")
    if any(r["exit"] != 0 for r in res):
        sys.exit(1)


if __name__ == "__main__":
    main()
