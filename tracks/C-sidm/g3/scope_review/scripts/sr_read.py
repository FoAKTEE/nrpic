#!/usr/bin/env python3
"""Reviewer's own reader of G3 step 1a (four b = 0.1 members, N = 1e6, M/8).

Reads, per member, cc.nrpic.hst (restart rule: a row whose time is not later than the last kept
row replaces every kept row from its time on), cc.horizon_status_0.txt and
cc.horizon_summary_0.txt. Computes fates, marker crossing, 20 M block means of alpha_c -
alpha_c(0), the control-subtracted block means, excised rest mass, M_irr and its residual
sqrt(hrms) M_irr, jitter and growth of M_irr. Writes sr_read.json and fig_sr_read.{pdf,png}.
Written independently of longruns/scripts/g3a_read.py (not opened).

Usage: python3 sr_read.py --out DIR LABEL:Z:RUNDIR [...]   (first member with Z=ctrl is the control)
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, os.path.join(REPO, "python", "nrpic"))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_hist(path):
    """Numeric rows; restart rule applied on column 0 (time)."""
    kept = []
    with open(path) as fp:
        for line in fp:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            row = [float(x) for x in s.split()]
            t = row[0]
            while kept and kept[-1][0] >= t:
                kept.pop()
            kept.append(row)
    return np.array(kept)


def read_status(path):
    rows = []
    with open(path) as fp:
        for line in fp:
            if line.startswith("#"):
                continue
            body, _, reason = line.partition("#")
            v = body.split()
            if len(v) < 15:
                continue
            rows.append((int(v[0]), float(v[1]), int(v[2]), int(v[3]), int(v[4]), float(v[5]),
                         float(v[6]), float(v[9]), reason.strip()))
    # restart rule on time
    out = []
    for r in rows:
        while out and out[-1][1] >= r[1]:
            out.pop()
        out.append(r)
    return out


def read_summary(path):
    rows = []
    with open(path) as fp:
        for line in fp:
            if line.startswith("#"):
                continue
            v = line.split()
            if len(v) < 12:
                continue
            rows.append([float(x) for x in v])
    out = []
    for r in rows:
        while out and out[-1][1] >= r[1]:
            out.pop()
        out.append(r)
    return np.array(out)


def block_means(t, y, width=20.0, tmax=600.0):
    edges = np.arange(0.0, tmax + 1e-9, width)
    mids, means = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (t >= a) & (t < b)
        if m.sum() > 0:
            mids.append(0.5 * (a + b))
            means.append(float(np.mean(y[m])))
    return np.array(mids), np.array(means)


def crossing(t, y, level):
    idx = np.nonzero(y < level)[0]
    if len(idx) == 0:
        return None
    i = idx[0]
    if i == 0:
        return float(t[0])
    t0, t1, y0, y1 = t[i - 1], t[i], y[i - 1], y[i]
    return float(t0 + (level - y0) * (t1 - t0) / (y1 - y0))


def interior_extrema(x, y):
    """Indices of interior local minima and maxima of a block series."""
    mins = [i for i in range(1, len(y) - 1) if y[i] < y[i - 1] and y[i] <= y[i + 1]]
    maxs = [i for i in range(1, len(y) - 1) if y[i] > y[i - 1] and y[i] >= y[i + 1]]
    return mins, maxs


def member(label, z, rundir):
    hist = read_hist(os.path.join(rundir, "cc.nrpic.hst"))
    st = read_status(os.path.join(rundir, "cc.horizon_status_0.txt"))
    sm = read_summary(os.path.join(rundir, "cc.horizon_summary_0.txt"))
    t = hist[:, 0]
    alpha_c = hist[:, 12]
    alpha_min = hist[:, 15]
    sum_m0 = hist[0, 3]
    m_exc = hist[:, 17]
    bt, bm = block_means(t, alpha_c - alpha_c[0])
    res = dict(label=label, z=z, rundir=rundir, t_last=float(t[-1]), nrows=int(len(t)),
               sum_m0=float(sum_m0), sum_mW0=float(hist[0, 4]),
               alpha_min_low=float(alpha_min.min()), t_alpha_min_low=float(t[np.argmin(alpha_min)]),
               t_marker=crossing(t, alpha_min, 0.3), t_alpha01=crossing(t, alpha_min, 0.1),
               block_t=bt.tolist(), block_mean=bm.tolist(),
               block_min=float(bm.min()), block_max=float(bm.max()),
               t_block_min=float(bt[np.argmin(bm)]), t_block_max=float(bt[np.argmax(bm)]))
    # finder
    found = np.array([r[2] for r in st])
    times = np.array([r[1] for r in st])
    res["n_search"] = int(len(st))
    res["n_found"] = int(found.sum())
    reasons = {}
    for r in st:
        reasons[r[8]] = reasons.get(r[8], 0) + 1
    res["reasons"] = reasons
    if found.any():
        i0 = int(np.nonzero(found)[0][0])
        t_h = float(times[i0])
        run = 0
        for f in found[i0:]:
            if f:
                run += 1
            else:
                break
        res["t_H"] = t_h
        res["found_run_from_tH"] = run
        res["found_after_tH_all"] = bool(found[i0:].all())
        # summary rows: found ones have finite mass
        fm = np.isfinite(sm[:, 2])
        ts, ms, hr = sm[fm, 1], sm[fm, 2], sm[fm, 8]
        area = sm[fm, 7]
        mirr = np.sqrt(area / (16 * np.pi))
        res["mass_equals_area_mass_maxrel"] = float(np.max(np.abs(ms / mirr - 1)))
        resid = np.sqrt(np.abs(hr)) * ms
        res["resid_at_tH"] = float(resid[0])
        res["resid_median"] = float(np.median(resid))
        res["resid_last"] = float(resid[-1])
        res["resid_max"] = float(resid.max())
        # column 10 is the surface integral of H (fastflow.cpp:994), so the dimensionless mean
        # expansion is integral/area * M_irr = integral/(16 pi M_irr)
        hint = np.array([r[7] for r in st if r[2] == 1])
        res["mean_exp_times_m_absmax"] = float(np.max(np.abs(hint / (16 * np.pi * ms))))
        for dt in (0, 1, 50, 100):
            j = np.argmin(np.abs(ts - (t_h + dt)))
            res[f"Mirr_tH+{dt}"] = float(ms[j])
        res["Mirr_max"] = float(ms.max())
        res["t_Mirr_max"] = float(ts[np.argmax(ms)])
        res["Mirr_last"] = float(ms[-1])
        res["dMdt_at_tH"] = float((ms[1] - ms[0]) / (ts[1] - ts[0]))
        # jitter: rms about a cubic fit over [t_H + 150, end]
        w = ts >= t_h + 150
        if w.sum() > 10:
            c = np.polyfit(ts[w] - ts[w].mean(), ms[w], 3)
            fit = np.polyval(c, ts[w] - ts[w].mean())
            res["Mirr_jitter_rel"] = float(np.std(ms[w] - fit) / np.mean(ms[w]))
            d = np.diff(ms[w])
            res["Mirr_step_rms_rel"] = float(np.std(d) / np.mean(ms[w]))
        # excised rest mass at landmarks
        for name, tt in (("tmarker", res["t_marker"]), ("tH", t_h), ("tH+50", t_h + 50),
                         ("tH+100", t_h + 100), ("end", t[-1])):
            if tt is None:
                continue
            j = np.argmin(np.abs(t - tt))
            res[f"exc_frac_{name}"] = float(m_exc[j] / sum_m0)
        j0 = np.nonzero(m_exc > 0)[0]
        res["t_first_excision"] = float(t[j0[0]]) if len(j0) else None
        res["series_H"] = dict(t=ts.tolist(), M=ms.tolist(), resid=resid.tolist())
        res["series_exc"] = dict(t=t.tolist(), f=(m_exc / sum_m0).tolist(),
                                 alpha_min=alpha_min.tolist())
    else:
        res["t_H"] = None
    res["series_alpha"] = dict(t=t[::4].tolist(), alpha_min=alpha_min[::4].tolist(),
                               dac=(alpha_c - alpha_c[0])[::4].tolist())
    res["inputs"] = {f: sha256(os.path.join(rundir, f)) for f in
                     ("cc.nrpic.hst", "cc.horizon_status_0.txt", "cc.horizon_summary_0.txt")}
    return res


def selftest():
    """Restart rule and crossing on a synthetic history."""
    import tempfile
    d = tempfile.mkdtemp(dir=os.environ.get("NRPIC_RUN_DIR", "."))
    p = os.path.join(d, "h.txt")
    with open(p, "w") as fp:
        fp.write("# x\n")
        for tt in np.arange(0, 11, 1.0):
            fp.write(f"{tt} {1 - 0.1 * tt}\n")
        fp.write("# restart\n")
        for tt in np.arange(8, 13, 1.0):
            fp.write(f"{tt} {1 - 0.05 * tt}\n")
    h = read_hist(p)
    assert len(h) == 13 and abs(h[8, 1] - 0.6) < 1e-12, h
    # rows 8-10 of the first segment (0.2, 0.1, 0.0) are replaced: the minimum is 0.3 at t = 7
    assert abs(h[:, 1].min() - 0.3) < 1e-12, h
    c = crossing(h[:, 0], h[:, 1], 0.35)
    assert abs(c - 6.5) < 1e-12, c
    assert crossing(h[:, 0], h[:, 1], 0.25) is None
    os.remove(p)
    os.rmdir(d)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("members", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    selftest()
    res = []
    for spec in a.members:
        label, z, rd = spec.split(":", 2)
        res.append(member(label, z, rd))
    ctrl = [r for r in res if r["z"] == "ctrl"][0]
    for r in res:
        if r is ctrl:
            continue
        n = min(len(r["block_mean"]), len(ctrl["block_mean"]))
        d = np.array(r["block_mean"][:n]) - np.array(ctrl["block_mean"][:n])
        bt = np.array(r["block_t"][:n])
        mins, maxs = interior_extrema(bt, d)
        r["minus_ctrl"] = d.tolist()
        r["minus_ctrl_range"] = [float(d.min()), float(d.max())]
        r["minus_ctrl_interior_min_t"] = [float(bt[i]) for i in mins]
        r["minus_ctrl_interior_max_t"] = [float(bt[i]) for i in maxs]
        m1, m2 = interior_extrema(bt, np.array(r["block_mean"][:n]))
        r["own_interior_min_t"] = [float(bt[i]) for i in m1]
        r["own_interior_max_t"] = [float(bt[i]) for i in m2]
    bt = np.array(ctrl["block_t"])
    bm = np.array(ctrl["block_mean"])
    w = bt >= 100
    slope = np.polyfit(bt[w], bm[w], 1)[0]
    ctrl["drift_slope_100_600"] = float(slope)
    summary = []
    for r in res:
        s = {k: v for k, v in r.items() if not k.startswith("series") and k not in
             ("block_t", "block_mean", "minus_ctrl")}
        summary.append(s)
    with open(os.path.join(a.out, "sr_read.json"), "w") as fp:
        json.dump(dict(members=res), fp)
    with open(os.path.join(a.out, "sr_read_summary.json"), "w") as fp:
        json.dump(summary, fp, indent=1)
    for s in summary:
        print(json.dumps(s, indent=None)[:3000])
    figure(res, a.out)


def figure(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    cols = {"G3A-C": fs.PAL["blue"], "G3A-52": fs.PAL["green"], "G3A-56": fs.PAL["orange"],
            "G3A-60": fs.PAL["red"]}
    fig, axs = plt.subplots(2, 2, figsize=(8, 6.2))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.08, top=0.97, wspace=0.27, hspace=0.27)
    ax = axs[0, 0]
    for r in res:
        sa = r["series_alpha"]
        ax.plot(sa["t"], sa["alpha_min"], color=cols[r["label"]], label=f"{r['label']} ({r['z']})")
    ax.axhline(0.3, **fs.GUIDE)
    ax.set_xlabel("t / M")
    ax.set_ylabel(r"$\alpha_{\min}$")
    ax.set_xlim(0, 600)
    ax.legend(loc="lower left", ncol=2)
    ax = axs[0, 1]
    ctrl = [r for r in res if r["z"] == "ctrl"][0]
    for r in res:
        if r["label"] == "G3A-60":
            continue
        ax.plot(r["block_t"], r["block_mean"], "o-", ms=3, color=cols[r["label"]], label=r["label"])
        if "minus_ctrl" in r:
            ax.plot(r["block_t"][:len(r["minus_ctrl"])], r["minus_ctrl"], "--",
                    color=cols[r["label"]], label=r["label"] + " minus control")
    bt = np.array(ctrl["block_t"])
    ax.axhspan(-0.03, 0.03, color="0.5", alpha=0.08)
    ax.axhline(0, **fs.MASK_LINE)
    ax.set_xlabel("t / M")
    ax.set_ylabel(r"20 M block mean of $\alpha_c-\alpha_c(0)$")
    ax.set_xlim(0, 600)
    ax.legend(loc="upper left", ncol=2, fontsize=8)
    r60 = [r for r in res if r["label"] == "G3A-60"][0]
    ax = axs[1, 0]
    sh = r60["series_H"]
    se = r60["series_exc"]
    ax.plot(sh["t"], sh["M"], color=fs.PAL["red"], label=r"$M_{\rm irr}/M_{\rm ADM}$ (found searches)")
    fs.band(ax, np.array(sh["t"]), np.array(sh["M"]) - np.array(sh["resid"]),
            np.array(sh["M"]) + np.array(sh["resid"]), fs.PAL["red"])
    ax.plot(se["t"], np.array(se["f"]), color=fs.PAL["blue"], label="excised rest mass / sum m(0)")
    ax.axhline(1.0, **fs.GUIDE)
    ax.axvline(r60["t_H"], **fs.REF_LINE)
    ax.set_xlim(200, 600)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("t / M")
    ax.set_ylabel("fraction")
    ax.legend(loc="lower right")
    ax = axs[1, 1]
    ax.semilogy(sh["t"], sh["resid"], color=fs.PAL["red"], label=r"residual $\sqrt{\langle H^2\rangle}\,M_{\rm irr}$")
    ax.axhline(0.05, **fs.GUIDE)
    ax.set_xlim(200, 600)
    ax.set_xlabel("t / M")
    ax.set_ylabel("residual")
    ax.legend(loc="upper right")
    fs.save(fig, os.path.join(out, "fig_sr_read"))


if __name__ == "__main__":
    main()
