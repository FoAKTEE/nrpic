#!/usr/bin/env python3
"""Restart audit for decision 0054 item 2 and 0055 item 3 (lead of batch 44).

For each registered chain RUN_ID given, reads (read-only) the run directory under scratch/A-emd-pbh:
  - chain/input.athinput: whether <particles> deposit_adaptive is true;
  - chain/events.log: every continuation ("athena -r <file>") and the executable the chain started with;
  - the header of every restart file continued from: the simulation time and cycle (AthenaK restart layout:
    parameter dump up to "<par_end>\\n", then int nmb_total, int root_level, RegionSize (9 doubles),
    2 x RegionIndcs (19 ints each), double time, double dt, int ncycle; outputs/restart.cpp lines 216-237);
  - the card-hours of the run from its manifest.
Writes DIR/restart_audit.json and DIR/restart_audit.md, and a figure DIR/fig_restart_audit.{pdf,png}: for each
chain a bar from t = 0 to its end, a tick at every continuation, and the times its gate results are read at
(given as NAME@t pairs with --mark RUN_ID:NAME@t).

    restart_audit.py --out DIR RUN_ID ... [--mark RUN_ID:LABEL@T ...]
"""
import argparse
import json
import os
import re
import struct
import sys

S = "/data/haiyangw/nrpic/scratch/A-emd-pbh"
TRACK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def rst_header(path):
    with open(path, "rb") as f:
        buf = f.read(200000)
    k = buf.find(b"<par_end>")
    if k < 0:
        return None
    off = buf.index(b"\n", k) + 1
    off += 4 + 4 + 9 * 8 + 2 * 19 * 4          # RegionIndcs holds 19 ints (mesh/mesh.hpp)
    t, dt = struct.unpack_from("<dd", buf, off)
    (ncyc,) = struct.unpack_from("<i", buf, off + 16)
    return dict(time=t, dt=dt, ncycle=ncyc)


def deck_flag(path, key):
    sec = None
    for ln in open(path, errors="ignore"):
        s = ln.split("#")[0].strip()
        m = re.match(r"<(\w+)>", s)
        if m:
            sec = m.group(1)
            continue
        if sec == "particles" and "=" in s:
            k, v = [x.strip() for x in s.split("=", 1)]
            if k == key:
                return v
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mark", action="append", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    marks = {}
    for m in a.mark:
        rid, rest = m.split(":", 1)
        lab, t = rest.rsplit("@", 1)
        marks.setdefault(rid, []).append((lab, float(t)))
    res = []
    for rid in a.runs:
        rd = os.path.join(S, rid)
        man = json.load(open(os.path.join(TRACK, "runs", rid, "manifest.json")))
        deck = os.path.join(rd, "chain", "input.athinput")
        r = dict(run=rid, purpose=(man.get("purpose") or "")[:160], core_tag=(man.get("code") or {}).get("core_tag"),
                 card_hours=(man.get("resources") or {}).get("gpu_hours"),
                 deposit_adaptive=deck_flag(deck, "deposit_adaptive") if os.path.isfile(deck) else None)
        exe, conts, end = None, [], None
        ev = os.path.join(rd, "chain", "events.log")
        for ln in open(ev, errors="ignore"):
            m = re.search(r"start/resume: exe=(\S+)", ln)
            if m and exe is None:
                exe = m.group(1)
            m = re.search(r"attempt \d+: athena -r (\S+)", ln)
            if m:
                h = rst_header(m.group(1))
                conts.append(dict(file=os.path.basename(m.group(1)), **(h or {})))
            m = re.search(r"finished: time=(\S+) cycle=(\d+)", ln)
            if m:
                end = float(m.group(1))
        r["exe"] = exe
        r["continuations"] = conts
        r["end_time"] = end
        r["first_continuation_time"] = min((c["time"] for c in conts if "time" in c), default=None)
        r["marks"] = [dict(label=l, t=t, after_first_continuation=(r["first_continuation_time"] is not None
                                                                   and t > r["first_continuation_time"]))
                      for l, t in marks.get(rid, [])]
        res.append(r)
        print("==", rid, r["core_tag"], "deposit_adaptive =", r["deposit_adaptive"], "card-h", r["card_hours"],
              "end", end)
        print("   continued from t =", ", ".join("%.4g" % c["time"] for c in conts if "time" in c) or "(none)")
        for mk in r["marks"]:
            print("   result %-40s t = %8.3f  after first continuation: %s" % (mk["label"], mk["t"],
                                                                             mk["after_first_continuation"]))
    json.dump(res, open(os.path.join(a.out, "restart_audit.json"), "w"), indent=1)
    L = ["| run | release | deposit_adaptive | continued from t = | end t | results read at (after a continuation?) | card-h |",
         "|---|---|---|---|---|---|---|"]
    for r in res:
        L.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            r["run"], r["core_tag"], r["deposit_adaptive"],
            ", ".join("%.4g" % c["time"] for c in r["continuations"] if "time" in c) or "none",
            r["end_time"], "; ".join("%s %.3g (%s)" % (m["label"], m["t"], "yes" if m["after_first_continuation"]
                                                       else "no") for m in r["marks"]) or "-",
            r["card_hours"]))
    open(os.path.join(a.out, "restart_audit.md"), "w").write("\n".join(L) + "\n")

    sys.path.insert(0, os.path.join(TRACK, "note", "scripts"))
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(figsize=(fs.FULL_WIDTH, 0.45 * len(res) + 0.9))
    fig.subplots_adjust(left=0.30, right=0.98, bottom=0.2, top=0.95)
    for i, r in enumerate(res):
        y = len(res) - 1 - i
        e = r["end_time"] or max([c.get("time", 0) for c in r["continuations"]] + [1])
        ax.plot([0, e], [y, y], color="0.7", lw=4, solid_capstyle="butt")
        for c in r["continuations"]:
            if "time" in c:
                ax.plot([c["time"]], [y], "|", color=fs.PAL["red"], ms=12, mew=1.5)
        for m in r["marks"]:
            ax.plot([m["t"]], [y], "v", color=fs.PAL["blue"], ms=5)
            ax.annotate(m["label"], (m["t"], y), xytext=(0, 6), textcoords="offset points", fontsize=5, ha="center")
    ax.set_yticks(range(len(res)))
    ax.set_yticklabels(["%s (%s)" % (r["run"], r["core_tag"]) for r in res][::-1], fontsize=6)
    ax.set_xlabel(r"$t$ (code units of the run)")
    ax.set_title("red: continued from a restart file (deposit_adaptive); blue: where a gate result is read",
                 fontsize=7)
    fs.save(fig, os.path.join(a.out, "fig_restart_audit"))


if __name__ == "__main__":
    main()
