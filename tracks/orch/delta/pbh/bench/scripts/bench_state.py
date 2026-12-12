#!/usr/bin/env python3
"""Shared bisection of one benchmark across card tasks (bench/README.md, section 4). Standard library only.

    bench_state.py init   STATE_DIR --config CONFIG.json     (refuses an existing state)
    bench_state.py assign STATE_DIR --worker W [--peek]        -> JSON {action: run|resume|none, ...}
    bench_state.py record STATE_DIR --label L --decision DECISION.json
    bench_state.py beat   STATE_DIR --label L
    bench_state.py status STATE_DIR

STATE_DIR/state.json holds the configuration and every run: label, amplitude, worker (the queue task name
without its ".rN" suffix), status inflight|done, decision collapse|dispersal|undecided|failed. Under an
exclusive lock (STATE_DIR/lock).

Bracket: lo = largest amplitude that dispersed, hi = smallest that collapsed (each verified by a run).
Assignment, in order:
  1. the worker's own run in flight (a task requeued at the end of a lane resumes it);
  2. nothing if lo >= hi (non-monotone: stop and report), if hi - lo <= target, or if max_runs are spent;
  3. the configured initial amplitudes not yet taken and inside the bracket;
  4. with one end missing: one step of `spacing` beyond the outermost amplitude, at most `max_ahead`
     amplitudes in flight beyond the known end;
  5. the midpoint of the widest gap among lo, hi and the amplitudes in flight between them, if that gap
     is wider than the target; else nothing (the runs in flight finish the bracket).
A run in flight whose task is neither pending nor running in the queue and whose last beat is older than
`stale_s` is taken over by the asking worker.
Amplitudes are rounded to `grid`. Undecided runs (after their one extension) take part in the spacing of
new points but not in the bracket.
"""
import argparse
import fcntl
import json
import os
import re
import sys
import time

QUEUE = "/work/hdd/bfvt/hwang57/nrpic/scratch/orch/queue"


def base(w):
    return re.sub(r"(\.r\d+)+$", "", w)


class State:
    def __init__(self, d):
        self.d = d
        self.path = os.path.join(d, "state.json")

    def __enter__(self):
        self.lk = open(os.path.join(self.d, "lock"), "a+")
        fcntl.flock(self.lk, fcntl.LOCK_EX)
        self.s = json.load(open(self.path))
        return self.s

    def save(self):
        tmp = self.path + ".tmp"
        json.dump(self.s, open(tmp, "w"), indent=1)
        os.replace(tmp, self.path)

    def __exit__(self, *a):
        fcntl.flock(self.lk, fcntl.LOCK_UN)
        self.lk.close()


def bracket(s):
    runs = [r for r in s["runs"].values() if r["status"] == "done"]
    D = [r["amp"] for r in runs if r["decision"] == "dispersal"]
    C = [r["amp"] for r in runs if r["decision"] == "collapse"]
    return (max(D) if D else None), (min(C) if C else None)


def task_alive(worker):
    for sub in ("pending", "running"):
        p = os.path.join(QUEUE, sub)
        if not os.path.isdir(p):
            continue
        for f in os.listdir(p):
            if base(f.split("__", 1)[-1]) == worker:
                return True
    return False


def new_run(s, amp, worker):
    c = s["config"]
    k = len(s["runs"]) + 1
    label = "%s-%02d-a%s" % (c["bench"], k, ("%.6f" % amp).rstrip("0").rstrip("."))
    chain = os.path.join(c["chains"], label)
    s["runs"][label] = dict(label=label, amp=amp, worker=worker, status="inflight", chain=chain,
                            started=time.time(), beat=time.time(), segments=0)
    return label


def choose(s, worker):
    c = s["config"]
    g = c["grid"]
    rnd = lambda v: round(round(v / g) * g, 10)
    for lab, r in s["runs"].items():
        if r["status"] == "inflight" and r["worker"] == worker:
            return "resume", lab
    now = time.time()
    for lab, r in s["runs"].items():
        if (r["status"] == "inflight" and now - r.get("beat", 0) > c.get("stale_s", 1800)
                and not task_alive(r["worker"])):
            r["previous_workers"] = r.get("previous_workers", []) + [r["worker"]]
            r["worker"] = worker
            return "resume", lab
    lo, hi = bracket(s)
    if lo is not None and hi is not None:
        if lo >= hi:
            s["flag"] = "non-monotone: dispersal at %g >= collapse at %g" % (lo, hi)
            return "none", s["flag"]
        if hi - lo <= c["target"] + 1e-12:
            return "none", "bracket [%g, %g] reached the target %g" % (lo, hi, c["target"])
    if len(s["runs"]) >= c["max_runs"]:
        return "none", "max_runs %d spent" % c["max_runs"]
    taken = sorted(r["amp"] for r in s["runs"].values())
    inflight = sorted(r["amp"] for r in s["runs"].values() if r["status"] == "inflight")
    for p in c["initial"]:
        if any(abs(p - q) < g / 2 for q in taken):
            continue
        if (lo is None or p > lo) and (hi is None or p < hi):
            return "new", rnd(p)
    if lo is None:
        below = [a for a in inflight if hi is None or a < hi]
        if len(below) >= c.get("max_ahead", 2):
            return "none", "waiting for the runs below %s" % hi
        return "new", rnd(min(taken) - c["spacing"])
    if hi is None:
        above = [a for a in inflight if a > lo]
        if len(above) >= c.get("max_ahead", 2):
            return "none", "waiting for the runs above %s" % lo
        return "new", rnd(max(taken) + c["spacing"])
    pts = sorted(set([lo, hi] + [a for a in taken if lo < a < hi]))
    gaps = sorted(((pts[i + 1] - pts[i], i) for i in range(len(pts) - 1)), reverse=True)
    w, i = gaps[0]
    if w <= c["target"] + 1e-12:
        return "none", "the runs in flight close the bracket"
    p = rnd(0.5 * (pts[i] + pts[i + 1]))
    if any(abs(p - q) < g / 2 for q in taken) or not (pts[i] < p < pts[i + 1]):
        return "none", "grid exhausted in [%g, %g]" % (pts[i], pts[i + 1])
    return "new", p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("init", "assign", "record", "beat", "status"))
    ap.add_argument("state")
    ap.add_argument("--config")
    ap.add_argument("--worker")
    ap.add_argument("--peek", action="store_true")
    ap.add_argument("--label")
    ap.add_argument("--decision")
    a = ap.parse_args()
    if a.cmd == "init":
        if os.path.exists(os.path.join(a.state, "state.json")):
            sys.exit("state exists: " + a.state)
        os.makedirs(a.state, exist_ok=True)
        c = json.load(open(a.config))
        os.makedirs(c["chains"], exist_ok=True)
        json.dump(dict(config=c, runs={}, created=time.time()), open(os.path.join(a.state, "state.json"), "w"),
                  indent=1)
        print("initialised", a.state)
        return
    st = State(a.state)
    with st as s:
        if a.cmd == "assign":
            w = base(a.worker)
            act, v = choose(s, w)
            if act == "new" and not a.peek:
                lab = new_run(s, v, w)
                act, v = "run", lab
            out = dict(action=act)
            if act in ("run", "resume", "new"):
                if act == "new":
                    out.update(amp=v)
                else:
                    r = s["runs"][v]
                    if not a.peek:
                        r["segments"] += 1
                        r["beat"] = time.time()
                    out.update(label=v, amp=r["amp"], chain=r["chain"], segment=r["segments"],
                               **{k: s["config"][k] for k in ("bench", "profile", "deck", "file_n", "tlim",
                                                              "tlim_ext", "eps", "box", "rm", "extra")})
            else:
                out["why"] = v
                out["transient"] = v.startswith("waiting") or v.startswith("the runs in flight")
            lo, hi = bracket(s)
            out.update(lo=lo, hi=hi)
            if not a.peek:
                st.save()
            print(json.dumps(out))
        elif a.cmd == "beat":
            s["runs"][a.label]["beat"] = time.time()
            st.save()
        elif a.cmd == "record":
            r = s["runs"][a.label]
            dec = json.load(open(a.decision))
            r["status"] = "done"
            r["decision"] = dec.get("decision", "failed")
            r["result"] = {k: dec[k] for k in dec if k != "runs"}
            r["finished"] = time.time()
            st.save()
            lo, hi = bracket(s)
            print(json.dumps(dict(label=a.label, decision=r["decision"], lo=lo, hi=hi)))
        else:
            lo, hi = bracket(s)
            rows = sorted(s["runs"].values(), key=lambda r: r["amp"])
            print(json.dumps(dict(bench=s["config"]["bench"], lo=lo, hi=hi,
                                  width=(hi - lo) if (lo is not None and hi is not None) else None,
                                  flag=s.get("flag"),
                                  runs=[(r["label"], r["amp"], r["status"], r.get("decision"),
                                         (r.get("result") or {}).get("t_decision")) for r in rows]), indent=1))


if __name__ == "__main__":
    main()
