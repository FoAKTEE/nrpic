#!/usr/bin/env python3
"""Fresh reader's own crossing measure J = det(dx/dq) from NRPSNAP1 particle snapshots (batch 76).

Written for stage/G2/fresh_reader without importing any of Track A's readers.

    jreader.py run   --name NAME --dirs DIR [DIR ...] --box L --out OUT.json [--hst H [H ...]] [--tmax T]
    jreader.py test  --out DIR            (analytic Zel'dovich test, writes its own snapshots first)

Method. The Lagrangian lattice index of every particle is fixed from its position in the FIRST snapshot (t = 0):
q = nearest site of the lattice of spacing h = L/n (n = N^(1/3)), after removing the common offset of the lattice
(median of x mod h). Later snapshots are put back on that lattice by tag. For each cell (i,j,k) the forward edge
vectors e_d = x(q + h e_d) - x(q) are unwrapped to the minimum image of the periodic box and J = det[e1 e2 e3] / h^3.
A cell with a removed corner particle is undefined and left out (counted). The central element is the lattice site
nearest the origin (the peak): J of the cell whose first corner it is ("fwd"), and the minimum over the eight cells
that share it as a corner ("min8"). The crossing bracket is (last snapshot with min J > 0, first with min J <= 0].
Snapshot times are mapped to the probe proper time (column 15 of nrpic.hst) by linear interpolation; for a run
continued in a second directory the histories are joined at the first time of the second.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np


def read_snap(path):
    with open(path, "rb") as f:
        magic = f.read(8)
        if magic != b"NRPSNAP1":
            raise ValueError(f"{path}: bad magic {magic!r}")
        t = float(np.frombuffer(f.read(8), "<f8")[0])
        n = int(np.frombuffer(f.read(8), "<i8")[0])
        cyc = int(np.frombuffer(f.read(8), "<i8")[0])
        rec = np.frombuffer(f.read(56 * n), "<f8").reshape(n, 7)
        tag = np.frombuffer(f.read(4 * n), "<i4").astype(np.int64)
    return dict(t=t, n=n, cycle=cyc, x=rec[:, 0:3].copy(), u=rec[:, 3:6].copy(), m=rec[:, 6].copy(), tag=tag)


def write_snap(path, t, x, u, m, tag, cycle=0):
    n = len(tag)
    with open(path, "wb") as f:
        f.write(b"NRPSNAP1")
        f.write(np.array([t], "<f8").tobytes())
        f.write(np.array([n, cycle], "<i8").tobytes())
        rec = np.zeros((n, 7))
        rec[:, 0:3] = x
        rec[:, 3:6] = u
        rec[:, 6] = m
        f.write(rec.astype("<f8").tobytes())
        f.write(tag.astype("<i4").tobytes())
        f.write(np.zeros(n, "<i4").tobytes())
        f.write(np.zeros(n, "<f8").tobytes())


class Lattice:
    def __init__(self, snap0, box):
        self.L = box
        n = int(round(snap0["n"] ** (1.0 / 3.0)))
        assert n ** 3 == snap0["n"], "first snapshot is not a full cubic lattice"
        self.n = n
        self.h = box / n
        x = snap0["x"]
        lo = -box / 2.0
        self.off = np.array([np.median(np.mod(x[:, d] - lo, self.h)) for d in range(3)])
        # the offset is either ~0 or ~h/2; fold values near h onto 0
        self.off = np.where(self.off > 0.75 * self.h, self.off - self.h, self.off)
        idx = np.rint((x - lo - self.off) / self.h).astype(np.int64) % n
        disp = x - (lo + self.off + idx * self.h)
        disp -= box * np.rint(disp / box)
        self.max_disp_over_h = float(np.abs(disp).max() / self.h)
        lin = idx[:, 0] + n * (idx[:, 1] + n * idx[:, 2])
        assert len(np.unique(lin)) == n ** 3, "lattice assignment not one-to-one"
        self.tagmax = int(snap0["tag"].max())
        self.tag2lin = np.full(self.tagmax + 1, -1, np.int64)
        self.tag2lin[snap0["tag"]] = lin
        # lattice site nearest the origin
        qd = [lo + self.off[d] + np.arange(n) * self.h for d in range(3)]
        self.c = np.array([int(np.argmin(np.abs(qd[d]))) for d in range(3)])
        self.qc = [float(qd[d][self.c[d]]) for d in range(3)]

    def grid(self, snap):
        n = self.n
        X = np.full((n ** 3, 3), np.nan)
        ok = snap["tag"] <= self.tagmax
        lin = self.tag2lin[snap["tag"][ok]]
        good = lin >= 0
        X[lin[good]] = snap["x"][ok][good]
        return X.reshape(n, n, n, 3, order="F")   # index [i, j, k, d] with lin = i + n j + n^2 k

    def jac(self, X):
        L = self.L
        e = []
        for ax in range(3):
            d = np.roll(X, -1, axis=ax) - X
            d -= L * np.rint(d / L)
            e.append(d)
        J = (e[0][..., 0] * (e[1][..., 1] * e[2][..., 2] - e[1][..., 2] * e[2][..., 1])
             - e[0][..., 1] * (e[1][..., 0] * e[2][..., 2] - e[1][..., 2] * e[2][..., 0])
             + e[0][..., 2] * (e[1][..., 0] * e[2][..., 1] - e[1][..., 1] * e[2][..., 0]))
        return J / self.h ** 3


def read_hst(paths):
    """Join nrpic.hst files: rows of a later file replace rows of earlier ones from its first time on."""
    out = None
    for p in paths:
        rows = []
        with open(p) as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                rows.append([float(v) for v in line.split()])
        a = np.array(rows)
        if out is None:
            out = a
        else:
            out = np.vstack([out[out[:, 0] < a[0, 0]], a])
    # a run continued in place may repeat times after its restart: keep the first row of each time, increasing
    keep = [0]
    for i in range(1, len(out)):
        if out[i, 0] > out[keep[-1], 0]:
            keep.append(i)
    return out[keep]


def run(a):
    files = []
    for d in a.dirs:
        files += sorted(glob.glob(os.path.join(d, "*.part.*.bin")))
    snaps_t = {}
    for f in files:      # a continuation may repeat a time: keep the later directory's file
        with open(f, "rb") as fh:
            fh.read(8)
            t = float(np.frombuffer(fh.read(8), "<f8")[0])
        snaps_t[round(t, 9)] = f
    times = sorted(snaps_t)
    if a.tmax is not None:
        times = [t for t in times if t <= a.tmax + 1e-9]
    if getattr(a, "tmin", None) is not None:      # keep the first snapshot (the lattice) and those from tmin on
        times = [times[0]] + [t for t in times[1:] if t >= a.tmin - 1e-9]
    s0 = read_snap(snaps_t[times[0]])
    lat = Lattice(s0, a.box)
    hst = read_hst(a.hst) if a.hst else None
    rows = []
    c = lat.c
    for t in times:
        s = read_snap(snaps_t[t])
        X = lat.grid(s)
        J = lat.jac(X)
        valid = np.isfinite(J)
        jmin = float(np.nanmin(J))
        where = np.unravel_index(int(np.nanargmin(J)), J.shape)
        j8 = [J[(c[0] - a0) % lat.n, (c[1] - b0) % lat.n, (c[2] - g0) % lat.n]
              for a0 in (0, 1) for b0 in (0, 1) for g0 in (0, 1)]
        r = dict(t=t, file=os.path.basename(snaps_t[t]), n_particles=s["n"], n_cells_undefined=int((~valid).sum()),
                 J_min=jmin, J_min_cell=[int(v) for v in where],
                 J_min_cell_offset_from_centre=[int(((where[d] - c[d] + lat.n // 2) % lat.n) - lat.n // 2) for d in range(3)],
                 J_centre_fwd=float(J[c[0], c[1], c[2]]), J_centre_min8=float(np.nanmin(j8)))
        if hst is not None:
            r["tau_probe"] = float(np.interp(t, hst[:, 0], hst[:, 14]))
            r["alpha_probe"] = float(np.interp(t, hst[:, 0], hst[:, 12]))
        rows.append(r)
        print(f"{r['file']} t={t:8.3f} Jmin={jmin:+.5f} at off {r['J_min_cell_offset_from_centre']} "
              f"Jc_fwd={r['J_centre_fwd']:+.5f} Jc_min8={r['J_centre_min8']:+.5f}"
              + (f" tau={r['tau_probe']:.3f}" if hst is not None else ""), flush=True)
    res = dict(name=a.name, dirs=[os.path.abspath(d) for d in a.dirs], box=a.box, n=lat.n, h=lat.h,
               lattice_offset=lat.off.tolist(), centre_site=lat.c.tolist(), centre_q=lat.qc,
               max_disp_over_h_t0=lat.max_disp_over_h, rows=rows)
    for key in ("J_min", "J_centre_fwd", "J_centre_min8"):
        prev = None
        for r in rows:
            if r[key] <= 0.0:
                res[f"first_{key}_le0"] = dict(t=[prev["t"] if prev else None, r["t"]],
                                              tau=[prev.get("tau_probe") if prev else None, r.get("tau_probe")])
                break
            prev = r
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k.startswith("first_")}, indent=1))


def test(a):
    """Planted Zel'dovich field: x = q + D A/k sin(k q_d) per axis, so J = prod_d (1 + D A cos(k q_d)),
    first zero at D A = 1 (cells around q_d = pi/k, the peak placed at a lattice site by the shift)."""
    os.makedirs(a.out, exist_ok=True)
    n, L = 32, 20.0
    h = L / n
    k = 2 * np.pi / L
    A = 1.0
    lo = -L / 2
    i = np.arange(n)
    q1 = lo + i * h                                  # a site at q = 0 (index 16)
    Q = np.stack(np.meshgrid(q1, q1, q1, indexing="ij"), -1).reshape(-1, 3)
    # convergent displacement towards q = 0: x_d = q_d - D A/k sin(k q_d) -> J = prod (1 - D A cos(k q_d))
    rng = np.random.default_rng(76)
    tags = rng.permutation(n ** 3)                  # tags not in lattice order
    Ds = [0.0, 0.3, 0.6, 0.9, 0.97, 1.04, 1.2]       # crossing at D = 1 inside (0.97, 1.04]
    rows = []
    for s, D in enumerate(Ds):
        X = Q - D * A / k * np.sin(k * Q)
        X = lo + np.mod(X - lo, L)
        order = rng.permutation(n ** 3)
        keep = order if s < 4 else order[:-5]       # remove 5 particles from snapshot 4 on
        write_snap(os.path.join(a.out, f"test.part.{s:05d}.bin"), D, X[keep], np.zeros((len(keep), 3)),
                   np.ones(len(keep)), tags[keep], cycle=s)
    ns = argparse.Namespace(name="T0", dirs=[a.out], box=L, out=os.path.join(a.out, "T0.json"), hst=None, tmax=None, tmin=None)
    run(ns)
    res = json.load(open(os.path.join(a.out, "T0.json")))
    # closed form of the forward-difference J: the map is separable, so J(i,j,k) = f_i f_j f_k with
    # f_i = 1 - (D A / (k h)) (sin(k q_{i+1}) - sin(k q_i)); first zero of min J at D A = k h / sin(k h)
    qn = np.append(q1, q1[0] + L)
    out = []
    for r, D in zip(res["rows"], Ds):
        f = 1.0 - D * A / (k * h) * (np.sin(k * qn[1:]) - np.sin(k * qn[:-1]))
        Jex = f[:, None, None] * f[None, :, None] * f[None, None, :]
        out.append(dict(D=D, J_min_reader=r["J_min"], J_min_exact=float(Jex.min()),
                        diff_min=r["J_min"] - float(Jex.min()),
                        J_centre_fwd_reader=r["J_centre_fwd"], J_centre_fwd_exact=float(f[16] ** 3),
                        diff_centre=r["J_centre_fwd"] - float(f[16] ** 3),
                        J_continuum_centre=(1 - D * A) ** 3, undefined=r["n_cells_undefined"]))
    D_cross = (k * h) / np.sin(k * h) / A
    json.dump(dict(cases=out, D_cross_exact=D_cross, bracket=res.get("first_J_min_le0"),
                   bracket_centre=res.get("first_J_centre_fwd_le0")),
              open(os.path.join(a.out, "T0_check.json"), "w"), indent=1)
    print("D_cross exact", D_cross)
    for o in out:
        print(o)
    print("bracket", res.get("first_J_min_le0"), "centre", res.get("first_J_centre_fwd_le0"))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--name", required=True)
    r.add_argument("--dirs", nargs="+", required=True)
    r.add_argument("--box", type=float, default=20.0)
    r.add_argument("--hst", nargs="*", default=None)
    r.add_argument("--tmax", type=float, default=None)
    r.add_argument("--tmin", type=float, default=None)
    r.add_argument("--out", required=True)
    t = sub.add_parser("test")
    t.add_argument("--out", required=True)
    a = ap.parse_args()
    run(a) if a.cmd == "run" else test(a)


if __name__ == "__main__":
    main()
