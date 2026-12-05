#!/usr/bin/env python3
"""F6 (source item C1): the collapse runs, from their history files and the horizon finder's files.

  f6_analyse.py OUT LABEL=RUNDIR[,RUNDIR...] ...

Each label is one chain; its run directories are the segments in order. Writes OUT/f6.txt and
OUT/f6.png. The "central lapse over the lapse at the box corner" of the prediction is read as
alpha-min/alpha-max of the history record (the minimum sits at the peak, the maximum far from it).
"""
import glob, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hst

def cat(runs, kind):
    cols = None
    for r in runs:
        try:
            h = hst.read(hst.find(r, kind))
        except Exception:
            continue
        h = {k: np.asarray(v, dtype=float) for k, v in h.items()}
        if cols is None:
            cols = h
        else:
            keep = h["time"] > cols["time"][-1]
            cols = {k: np.concatenate([cols[k], h[k][keep]]) for k in cols}
    return cols

def table(runs, pattern):
    rows = []
    for r in runs:
        for f in sorted(glob.glob(os.path.join(r, pattern))):
            for line in open(f):
                if line.startswith("#") or not line.strip():
                    continue
                line = line.split("#")[0].split()
                try:
                    rows.append([float(x) for x in line])
                except ValueError:
                    pass
    if not rows:
        return np.zeros((0, 1))
    n = min(len(x) for x in rows)
    a = np.array([x[:n] for x in rows])
    return a[np.argsort(a[:, 1], kind="stable")]

def axis_expansion(runs):
    """Expansion of the outgoing null rays of the coordinate spheres, from the slices along the x axis.

    In spherical symmetry, on the x axis: areal radius R = |x| sqrt(gamma_yy), proper radial step
    dl = sqrt(gamma_xx) d|x|, and Theta = (2/R) dR/dl - 2 K_yy/gamma_yy. Returned per slice: time, the
    smallest Theta R/2 over 0.3 < |x| < half the box, the |x| and R there; and the last profile.
    A value below zero is a trapped coordinate sphere, whatever the horizon finder says.
    """
    rows, prof = [], None
    seen = set()
    for r in runs:
        for f in sorted(glob.glob(os.path.join(r, "tab", "*.z4c.*.tab"))):
            head = open(f).readline()
            m = re.search(r"time=([0-9.eE+-]+)", head)
            if not m or float(m.group(1)) in seen:
                continue
            t = float(m.group(1)); seen.add(t)
            names = open(f).readlines()[1].lstrip("#").split()
            d = np.loadtxt(f)
            col = {n: d[:, i] for i, n in enumerate(names)}
            best = None
            for sign in (1.0, -1.0):
                sel = col["x1v"]*sign > 0
                x = col["x1v"][sel]*sign
                o = np.argsort(x)
                x = x[o]
                g = {k: col[k][sel][o] for k in ("z4c_chi", "z4c_gxx", "z4c_gyy", "z4c_Khat", "z4c_Ayy", "z4c_Theta", "z4c_alpha")}
                R = x*np.sqrt(g["z4c_gyy"]/g["z4c_chi"])
                dRdl = np.gradient(R, x)/np.sqrt(g["z4c_gxx"]/g["z4c_chi"])
                th = dRdl - R*(g["z4c_Ayy"]/g["z4c_gyy"] + (g["z4c_Khat"] + 2.0*g["z4c_Theta"])/3.0)
                ok = (x > 0.3) & (x < 0.45*(col["x1v"].max() - col["x1v"].min()))
                i = int(np.argmin(np.where(ok, th, np.inf)))
                if best is None or th[i] < best[1]:
                    best = (t, th[i], x[i], R[i])
                if sign > 0:
                    last = (t, x, th, g["z4c_alpha"], R)
            rows.append(best)
            if prof is None or last[0] > prof[0]:
                prof = last
    rows.sort()
    return np.array(rows), prof

def cost(runs):
    out = dict(cpu_s=0.0, zc=0.0, wall_s=0.0, rss_kb=0.0, gpu_mib=0.0, cycles=0)
    for r in runs:
        log = open(os.path.join(r, "athena.log"), errors="replace").read() if os.path.exists(os.path.join(r, "athena.log")) else ""
        m = re.search(r"cpu time used\s*=\s*([0-9.e+-]+)", log)
        z = re.search(r"zone-cycles/cpu_second\s*=\s*([0-9.e+-]+)", log)
        if m:
            out["cpu_s"] += float(m.group(1))
            if z:
                out["zc"] += float(m.group(1))*float(z.group(1))
        c = re.findall(r"cycle=(\d+)", log)
        if c:
            out["cycles"] = max(out["cycles"], int(c[-1]))
        t = os.path.join(r, "time.txt")
        if os.path.exists(t):
            for line in open(t):
                if "Maximum resident" in line:
                    out["rss_kb"] = max(out["rss_kb"], float(line.split()[-1]))
                if "Elapsed (wall clock)" in line:
                    p = [float(x) for x in line.split()[-1].split(":")]
                    out["wall_s"] += sum(x*60**i for i, x in enumerate(reversed(p)))
        g = os.path.join(r, "athena.gpumem.csv")
        if os.path.exists(g):
            for line in open(g):
                p = line.split(",")
                try:
                    out["gpu_mib"] = max(out["gpu_mib"], float(p[1]))
                except (ValueError, IndexError):
                    pass
    return out

def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    chains = [(a.split("=", 1)[0], a.split("=", 1)[1].split(",")) for a in sys.argv[2:]]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 3, figsize=(16.5, 9))
    lines = []
    for n, (lab, runs) in enumerate(chains):
        c = "C%d" % n
        u, z = cat(runs, "user"), cat(runs, "z4c")
        hs, st = table(runs, "*horizon_summary_0.txt"), table(runs, "*horizon_status_0.txt")
        s = {}
        t = u["time"]
        ratio = u["alpha-min"]/u["alpha-max"]
        i = int(np.argmin(ratio))
        s["t_end"] = t[-1]
        s["lapse_ratio_min"] = ratio[i]; s["lapse_ratio_min_time"] = t[i]; s["lapse_ratio_end"] = ratio[-1]
        s["lapse_ratio_start"] = ratio[0]
        s["alpha_min_end"] = u["alpha-min"][-1]; s["alpha_max_end"] = u["alpha-max"][-1]
        s["alpha_min_smallest"] = float(np.min(u["alpha-min"]))
        dens = u["rho-max"]/u["rho-mean"]
        j = int(np.argmax(dens))
        s["rhomax_over_mean_start"] = dens[0]; s["rhomax_over_mean_max"] = dens[j]
        s["rhomax_over_mean_max_time"] = t[j]; s["rhomax_over_mean_end"] = dens[-1]
        s["W_max"] = float(np.max(u["W-max"])); s["D_min_smallest"] = float(np.min(u["D-min"]))
        s["a_end_from_chi_mean"] = float(u["chi-mean"][-1]**-0.5)
        nz = min(len(z["time"]), len(t))
        hrel = np.sqrt(np.abs(z["H-norm2"][:nz])/z["Volume"][:nz])/(16*math.pi*u["rho-mean"][:nz])
        s["H_rms_over_16pirho_start"] = hrel[0]; s["H_rms_over_16pirho_max"] = float(np.nanmax(hrel)); s["H_rms_over_16pirho_end"] = hrel[-1]
        found = st[st[:, 2] > 0.5] if st.shape[1] > 9 else np.zeros((0, 10))
        s["finder_calls"] = len(st); s["finder_found_calls"] = len(found)
        if len(found):
            s["horizon_first_time"] = found[0, 1]; s["horizon_first_area_mass"] = found[0, 6]
            s["horizon_first_meanradius"] = found[0, 7]
            s["horizon_last_time"] = found[-1, 1]; s["horizon_last_area_mass"] = found[-1, 6]
            s["horizon_last_meanradius"] = found[-1, 7]
        if st.shape[1] > 9 and len(st):
            k = int(np.argmin(st[:, 9]))
            s["trial_surface_mean_expansion_min"] = st[k, 9]; s["trial_surface_mean_expansion_min_time"] = st[k, 1]
        ex, prof = axis_expansion(runs)
        if len(ex):
            k = int(np.argmin(ex[:, 1]))
            s["axis_slices"] = len(ex)
            s["axis_ThetaR2_min"] = ex[k, 1]; s["axis_ThetaR2_min_time"] = ex[k, 0]
            s["axis_ThetaR2_min_x"] = ex[k, 2]; s["axis_ThetaR2_min_arealR"] = ex[k, 3]
            s["axis_ThetaR2_min_at_end"] = ex[-1, 1]; s["axis_ThetaR2_min_at_end_x"] = ex[-1, 2]
            neg = ex[ex[:, 1] < 0]
            s["axis_trapped_slices"] = len(neg)
            if len(neg):
                s["axis_first_trapped_time"] = neg[0, 0]; s["axis_first_trapped_x"] = neg[0, 2]
                s["axis_first_trapped_arealR"] = neg[0, 3]
            ax[1, 1].plot(ex[:, 0], ex[:, 1], c + "-", label=lab)
            ax[1, 2].semilogx(prof[1], prof[2], c + "-", label=lab + ", t = %g" % prof[0])
        # constraints along the x axis from the slices (the history norms may be blank, see the deck)
        cmax = []
        seen = set()
        for r in runs:
            for f in sorted(glob.glob(os.path.join(r, "tab", "*.con.*.tab"))):
                m = re.search(r"time=([0-9.eE+-]+)", open(f).readline())
                if not m or float(m.group(1)) in seen:
                    continue
                seen.add(float(m.group(1)))
                names = open(f).readlines()[1].lstrip("#").split()
                d = np.loadtxt(f)
                hc = d[:, names.index("con_H")]
                rm = np.interp(float(m.group(1)), t, u["rho-mean"])
                cmax.append((float(m.group(1)), np.sqrt(np.mean(hc**2))/(16*math.pi*rm), np.max(np.abs(hc))/(16*math.pi*rm),
                             abs(d[int(np.argmax(np.abs(hc))), names.index("x1v")])))
        if cmax:
            cmax = np.array(sorted(cmax))
            s["axis_H_rms_over_16pirho_start"] = cmax[0, 1]; s["axis_H_max_over_16pirho_start"] = cmax[0, 2]
            k = int(np.argmax(cmax[:, 2]))
            s["axis_H_max_over_16pirho_largest"] = cmax[k, 2]; s["axis_H_max_over_16pirho_largest_time"] = cmax[k, 0]
            s["axis_H_max_over_16pirho_largest_x"] = cmax[k, 3]
            s["axis_H_rms_over_16pirho_end"] = cmax[-1, 1]; s["axis_H_max_over_16pirho_end"] = cmax[-1, 2]
            s["axis_H_max_over_16pirho_end_x"] = cmax[-1, 3]
            ax[1, 0].semilogy(cmax[:, 0], cmax[:, 2], c + "--", label=lab + ": largest on the x axis")
        k = cost(runs)
        s["segments"] = len(runs); s["cycles"] = k["cycles"]; s["code_seconds"] = k["cpu_s"]
        s["zone_cycles"] = k["zc"]; s["zone_cycles_per_second"] = k["zc"]/k["cpu_s"] if k["cpu_s"] else float("nan")
        s["wall_seconds_with_start_and_outputs"] = k["wall_s"]; s["card_hours"] = k["wall_s"]/3600.0
        s["host_memory_GB"] = k["rss_kb"]/1048576.0; s["device_memory_GB"] = k["gpu_mib"]/1024.0
        lines.append(lab)
        for key in s:
            lines.append("   %-40s %s" % (key, ("%.6e" % s[key]) if isinstance(s[key], float) else s[key]))
        ax[0, 0].semilogy(t, ratio, c, label=lab)
        ax[0, 1].semilogy(t, dens, c, label=lab)
        ax[0, 2].semilogy(t, np.maximum(u["W-max"] - 1.0, 1e-16), c, label=lab)
        ax[1, 0].semilogy(t[:nz], np.where(hrel > 0, hrel, np.nan), c, label=lab + ": rms of the history")
    ax[0, 0].set_title("lapse: minimum over maximum"); ax[0, 0].axhline(0.9, color="k", ls=":")
    ax[0, 1].set_title("energy density: maximum over mean")
    ax[0, 2].set_title("largest Lorentz factor minus 1")
    ax[1, 0].set_title("Hamiltonian constraint / (16 pi mean rho)")
    ax[1, 1].set_title("smallest Theta R/2 of the coordinate spheres (x axis)"); ax[1, 1].axhline(0.0, color="k", ls=":")
    ax[1, 2].set_title("Theta R/2 along the x axis, last slice"); ax[1, 2].axhline(0.0, color="k", ls=":")
    for a in ax.flat:
        a.set_xlabel("x" if a is ax[1, 2] else "t"); a.grid(alpha=0.3)
        if a.get_legend_handles_labels()[0]:
            a.legend(fontsize=7)
    fig.suptitle("F6: spherical peak q = 1 in a radiation universe, root 64^3 with four static levels")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "f6.png"), dpi=100)
    open(os.path.join(out, "f6.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
