#!/usr/bin/env python3
"""Independent reading of the 256^3 sign pair of Track E (future/round1/check256).

Written from the dump format alone (coord/INTERFACES/scalar_field_2.md section 4,
multi_field.md section 6): 8 bytes magic NRSFDMP2; int64 nmb, nx1, nx2, nx3, nvar, cycle,
nnoise; double time; nvar names of 16 bytes; per MeshBlock int64 level, lx1, lx2, lx3,
double x1min..x3max, then nvar arrays of nx3 x nx2 x nx1 doubles, first index fastest.
nrpic.scalar_field.read_dump is used only as a cross-check of this reader.

Quantities (all at one dump time):
  h_ij = gt_ij - delta_ij, Fourier coefficient FFT/N^3 (box mean, mesh independent),
  continuum TT projection with n/|n|, power of a vector sum_ij |h^TT_ij|^2,
  shells by integer |n|^2, classes by the sorted |n_i| (a<=b<=c): axis (0,0,c), face (0,c,c),
  body (c,c,c), generic (else).
  Sign pair: E = (h(+) + h(-))/2, O = (h(+) - h(-))/2.
  Amplitude pair (s = 1, 1/2): A = 4 h(1/2) - h(1), B = 2 (h(1) - 2 h(1/2)).
  Per-vector cosine of two tensors X, Y: |sum W conj(X) Y| / sqrt(sum W|X|^2 sum W|Y|^2), after
  removing the half-cell phase of the cell-centred grid (x_i = (i + 1/2) dx), so that the
  coefficients of two meshes refer to the same origin.

Subcommands:
  selftest --out DIR          synthetic pair with a known answer (plane waves, scalar parts)
  read --p F --m F --one F --half F --out DIR   the four last dumps
"""
import argparse
import json
import os
import struct
import sys
import time

import numpy as np

try:
    import scipy.fft as sfft
except ImportError:    # pragma: no cover
    sfft = None

COMP = ["xx", "xy", "xz", "yy", "yz", "zz"]
WGT = {"xx": 1.0, "yy": 1.0, "zz": 1.0, "xy": 2.0, "xz": 2.0, "yz": 2.0}
IDX = {"xx": (0, 0), "xy": (0, 1), "xz": (0, 2), "yy": (1, 1), "yz": (1, 2), "zz": (2, 2)}
CLASSES = ["axis", "face", "body", "generic"]
NTHREADS = int(os.environ.get("OMP_NUM_THREADS", "1"))


# ----------------------------------------------------------------------------- reader
def dump_header(path):
    """Header of an NRSFDMP2 dump: dict with nx, nvar, cycle, time, names, the byte offset of
    the first MeshBlock record and the MeshBlock count."""
    with open(path, "rb") as fp:
        magic = fp.read(8)
        if magic != b"NRSFDMP2":
            raise ValueError(f"{path}: magic {magic!r}, this reader takes NRSFDMP2 only")
        nmb, nx1, nx2, nx3, nvar, cycle, nnoise = struct.unpack("<7q", fp.read(56))
        (t,) = struct.unpack("<d", fp.read(8))
        names = [fp.read(16).rstrip(b"\0").decode() for _ in range(nvar)]
        off = fp.tell()
        lev, lx1, lx2, lx3 = struct.unpack("<4q", fp.read(32))
        ext = struct.unpack("<6d", fp.read(48))
    size = os.path.getsize(path)
    ncell = nx1*nx2*nx3
    expect = off + nmb*(80 + 8*nvar*ncell)
    if size != expect:
        raise ValueError(f"{path}: size {size}, layout says {expect}")
    return dict(path=path, nmb=nmb, nx=(nx1, nx2, nx3), nvar=nvar, cycle=cycle,
                nnoise=nnoise, time=t, names=names, offset=off, level=lev,
                lx=(lx1, lx2, lx3), extent=ext)


def read_var(head, name):
    """One variable of a one-MeshBlock dump as an array [z, y, x] (C order; x fastest)."""
    if head["nmb"] != 1:
        raise ValueError("this reader takes one MeshBlock (all runs read here have one)")
    v = head["names"].index(name)
    nx1, nx2, nx3 = head["nx"]
    ncell = nx1*nx2*nx3
    off = head["offset"] + 80 + 8*v*ncell
    a = np.fromfile(head["path"], dtype="<f8", count=ncell, offset=off)
    return a.reshape(nx3, nx2, nx1)


# ----------------------------------------------------------------------------- Fourier
def fftn(a):
    if sfft is not None:
        return sfft.fftn(a, workers=max(1, NTHREADS))
    return np.fft.fftn(a)


def modes(n):
    """Integer wave numbers along one axis of an n-cell periodic box of length 2 pi."""
    return np.rint(np.fft.fftfreq(n, 1.0/n)).astype(np.int64)


def half_cell_phase(n):
    """exp(-i k dx/2) per axis index: FFT/N^3 times the product over axes is the
    coefficient referred to the origin x = 0 of a cell-centred grid (x_i = (i+1/2) dx)."""
    k = modes(n).astype(float)
    return np.exp(-1j*k*(np.pi/n))


def coefficients(field, phase=True):
    """FFT/N^3 of a real field [z, y, x], referred to x = 0 when phase is set."""
    n = field.shape[0]
    c = fftn(field)/float(field.size)
    if phase:
        p = half_cell_phase(n)
        c *= p[:, None, None]
        c *= p[None, :, None]
        c *= p[None, None, :]
    return c


def tt_chunk(h, kz, ky, kx):
    """Continuum TT projection of the tensor h[comp] (complex arrays of one chunk) with
    unit vectors (kx, ky, kz) broadcast to the chunk; returns dict comp -> TT part.
    h^TT = h - k v - v k + s k k - (1/2) P (tr h - s), v_i = h_ij k_j, s = k h k."""
    kv = {0: kx, 1: ky, 2: kz}

    def H(i, j):
        a, b = min(i, j), max(i, j)
        return h[[c for c in COMP if IDX[c] == (a, b)][0]]
    v = [H(i, 0)*kv[0] + H(i, 1)*kv[1] + H(i, 2)*kv[2] for i in range(3)]
    s = v[0]*kv[0] + v[1]*kv[1] + v[2]*kv[2]
    trh = H(0, 0) + H(1, 1) + H(2, 2)
    out = {}
    for c in COMP:
        i, j = IDX[c]
        pij = (1.0 if i == j else 0.0) - kv[i]*kv[j]
        out[c] = H(i, j) - kv[i]*v[j] - v[i]*kv[j] + s*kv[i]*kv[j] - 0.5*pij*(trh - s)
    return out


def class_of(nz, ny, nx):
    """Class index (0 axis, 1 face, 2 body, 3 generic) of integer vectors (broadcast)."""
    a = np.abs(np.broadcast_arrays(nz, ny, nx))
    a.sort(axis=0)
    lo, mid, hi = a[0], a[1], a[2]
    cls = np.full(lo.shape, 3, dtype=np.int64)
    cls[(lo == 0) & (mid == 0) & (hi > 0)] = 0
    cls[(lo == 0) & (mid > 0) & (mid == hi)] = 1
    cls[(lo > 0) & (lo == mid) & (mid == hi)] = 2
    return cls


class ShellBins:
    """Sums per (|n|^2, class) of quantities defined per vector."""

    def __init__(self, n):
        self.n = n
        self.n2max = 3*(n//2)**2
        self.size = 4*(self.n2max + 1)
        self.sums = {}
        self.count = np.zeros(self.size)

    def index(self, nz, ny, nx):
        n2 = nz*nz + ny*ny + nx*nx
        return (4*n2 + class_of(nz, ny, nx)).ravel()

    def add(self, name, idx, vals):
        if name not in self.sums:
            self.sums[name] = np.zeros(self.size)
        self.sums[name] += np.bincount(idx, weights=vals.ravel(), minlength=self.size)

    def rows(self, names):
        out = []
        for k in np.nonzero(self.count)[0]:
            n2, cls = divmod(int(k), 4)
            if n2 == 0:
                continue
            row = dict(n2=n2, cls=CLASSES[cls], count=int(self.count[k]))
            for nm in names:
                row[nm] = float(self.sums[nm][k])
            out.append(row)
        return out


def tensor_power(t):
    return sum(WGT[c]*(t[c].real**2 + t[c].imag**2) for c in COMP)


def tensor_dot(x, y):
    return sum(WGT[c]*np.conj(x[c])*y[c] for c in COMP)


# ----------------------------------------------------------------------------- analysis core
def analyse(fields, n, nsub=32, chunk=16, scalars=None):
    """fields: dict label -> dict comp -> complex coefficient array (n^3), all on one mesh.
    Returns per (n2, class) the TT power of every label, the per-vector TT parts on the
    sub-cube |n_i| <= nsub (for cosines between meshes) and scalar powers of `scalars`
    (dict label -> complex array)."""
    kk = modes(n)
    bins = ShellBins(n)
    sub = np.nonzero(np.abs(kk) <= nsub)[0]
    sub_tt = {lab: {c: np.zeros((len(sub),)*3, dtype=complex) for c in COMP} for lab in fields}
    pos = {int(i): p for p, i in enumerate(sub)}
    ny = kk[None, :, None]
    nx = kk[None, None, :]
    for z0 in range(0, n, chunk):
        zs = slice(z0, min(n, z0 + chunk))
        nz = kk[zs][:, None, None]
        n2 = (nz*nz + ny*ny + nx*nx).astype(float)
        norm = np.sqrt(np.where(n2 > 0, n2, 1.0))
        kz, kyv, kxv = nz/norm, ny/norm, nx/norm
        idx = bins.index(nz, ny, nx)
        bins.count += np.bincount(idx, minlength=bins.size)
        zsel = [p for p in range(zs.start, zs.stop) if p in pos]
        for lab, h in fields.items():
            hc = {c: h[c][zs] for c in COMP}
            tt = tt_chunk(hc, kz, kyv, kxv)
            p = tensor_power(tt)
            p[np.broadcast_to(n2 == 0, p.shape)] = 0.0
            bins.add("tt_" + lab, idx, p)
            if zsel:
                for c in COMP:
                    blk = tt[c][[q - zs.start for q in zsel]][:, sub][:, :, sub]
                    sub_tt[lab][c][[pos[q] for q in zsel]] = blk
        for lab, a in (scalars or {}).items():
            bins.add("sc_" + lab, idx, np.abs(a[zs])**2)
    return bins, sub_tt, kk[sub]


def cosines(x, y, ksub, n2max=1024, floor=0.0):
    """Per-vector cosine of two TT tensors on a common sub-cube; returns per (n2, class)
    the median cosine, the weighted mean (sum |dot| / sum |x||y|) and the vector count with
    power above `floor` in both, for |n|^2 <= n2max."""
    cdot = tensor_dot(x, y)
    dot = np.abs(cdot)
    px, py = tensor_power(x), tensor_power(y)
    nz, ny, nx = np.meshgrid(ksub, ksub, ksub, indexing="ij")
    n2 = nz*nz + ny*ny + nx*nx
    cls = class_of(nz, ny, nx)
    good = (n2 > 0) & (n2 <= n2max) & (px > floor) & (py > floor)
    key = (4*n2 + cls)[good]
    cs = (dot/np.sqrt(np.where(good, px*py, 1.0)))[good]
    rcs = (cdot.real/np.sqrt(np.where(good, px*py, 1.0)))[good]
    wnum = dot[good]
    wden = np.sqrt(px*py)[good]
    order = np.argsort(key, kind="stable")
    key, cs, rcs, wnum, wden = key[order], cs[order], rcs[order], wnum[order], wden[order]
    out = {}
    starts = np.r_[0, np.nonzero(np.diff(key))[0] + 1]
    ends = np.r_[starts[1:], len(key)]
    for s, e in zip(starts, ends):
        n2v, c = divmod(int(key[s]), 4)
        out[(n2v, CLASSES[c])] = dict(median=float(np.median(cs[s:e])),
                                      re_median=float(np.median(rcs[s:e])),
                                      wmean=float(wnum[s:e].sum()/wden[s:e].sum()),
                                      nvec=int(e - s))
    return out


def subcube(field_tt, ksub_from, ksub_to):
    """Restrict TT parts on the sub-cube ksub_from to the integer set ksub_to (same order)."""
    sel = np.array([int(np.nonzero(ksub_from == k)[0][0]) for k in ksub_to])
    return {c: field_tt[c][np.ix_(sel, sel, sel)] for c in COMP}


# ----------------------------------------------------------------------------- pair read
def metric_coeffs(head):
    """h_ij coefficients of one dump (dict comp -> complex array)."""
    out = {}
    for c in COMP:
        a = read_var(head, "g" + c)
        if c in ("xx", "yy", "zz"):
            a = a - 1.0
        out[c] = coefficients(a)
    return out


def even_odd(hp, hm):
    """Coefficient-wise E and O of two members (dicts comp -> array); frees nothing."""
    e = {c: 0.5*(hp[c] + hm[c]) for c in COMP}
    o = {c: 0.5*(hp[c] - hm[c]) for c in COMP}
    return e, o


def amp_pair(h1, hh):
    a = {c: 4.0*hh[c] - h1[c] for c in COMP}
    b = {c: 2.0*(h1[c] - 2.0*hh[c]) for c in COMP}
    return a, b


def merge_rows(r256, r128):
    """Join rows of the two meshes on (n2, class)."""
    m = {(r["n2"], r["cls"]): dict(r) for r in r256}
    for r in r128:
        key = (r["n2"], r["cls"])
        d = m.setdefault(key, dict(n2=r["n2"], cls=r["cls"]))
        for k, v in r.items():
            if k in ("n2", "cls"):
                continue
            d[k if k != "count" else "count128"] = v
    return [m[k] for k in sorted(m)]


def judge(rows, cos_oa, cos_eb):
    """The four predictions of round1 entry 6 and my checks (e)-(h), from the joined rows."""
    res = {}
    fg = [r for r in rows if r["cls"] in ("face", "generic") and r.get("count", 0) > 0]
    # (b) band 16 < |n| <= 32, face/generic: TT128 / O256 per class-shell and summed
    band = [r for r in fg if 256 < r["n2"] <= 1024 and r.get("tt_one", 0) > 0]
    rat = np.array([r["tt_one"]/r["tt_O"] for r in band])
    rat_n2 = {}
    for r in band:
        rat_n2.setdefault(r["n2"], [0.0, 0.0])
        rat_n2[r["n2"]][0] += r["tt_one"]
        rat_n2[r["n2"]][1] += r["tt_O"]
    rat_shell = np.array([a/b for a, b in rat_n2.values()])
    tot = sum(r["tt_one"] for r in band)/sum(r["tt_O"] for r in band)
    imin = int(np.argmin(rat))
    res["b"] = dict(n_class_shells=len(band), min=float(rat.min()),
                    min_at=dict(n2=band[imin]["n2"], cls=band[imin]["cls"]),
                    median=float(np.median(rat)), max=float(rat.max()),
                    min_per_n2=float(rat_shell.min()), band_sum_ratio=float(tot),
                    holds_as_written=bool(rat.min() >= 30.0),
                    refuted_as_written=bool(rat.min() < 10.0))
    # (c) shells n2 <= 4: E256 / TT128(s=1)
    low = [r for r in rows if r["n2"] <= 4]
    dev = {f'{r["n2"]}:{r["cls"]}': r["tt_E"]/r["tt_one"] - 1.0 for r in low}
    tot_c = sum(r["tt_E"] for r in low)/sum(r["tt_one"] for r in low) - 1.0
    res["c"] = dict(dev=dev, dev_sum=float(tot_c),
                    maxabs=float(max(abs(v) for v in dev.values())),
                    holds_as_written=bool(max(abs(v) for v in dev.values()) <= 0.10),
                    refuted_as_written=bool(max(abs(v) for v in dev.values()) > 0.25))
    # (d) first face/generic class-shell with O > E (by |n|^2 ascending)
    first = next((r for r in fg if r["tt_O"] > r["tt_E"]), None)
    per_n2 = {}
    for r in fg:
        per_n2.setdefault(r["n2"], [0.0, 0.0])
        per_n2[r["n2"]][0] += r["tt_E"]
        per_n2[r["n2"]][1] += r["tt_O"]
    first_n2 = next((k for k in sorted(per_n2) if per_n2[k][1] > per_n2[k][0]), None)
    fn = None if first is None else float(np.sqrt(first["n2"]))
    res["d"] = dict(first_class_shell=None if first is None else
                    dict(n2=first["n2"], cls=first["cls"], absn=fn,
                         E=first["tt_E"], O=first["tt_O"], count=first["count"]),
                    first_n2_face_generic_summed=None if first_n2 is None else
                    dict(n2=first_n2, absn=float(np.sqrt(first_n2))),
                    holds_as_written=bool(fn is None or fn >= 18.0),
                    refuted_as_written=bool(fn is not None and fn < 14.0))
    # (e) cosines O256 vs A128 on band shells (and all face/generic shells to |n| = 32)
    e_rows = [(k, v) for k, v in cos_oa.items() if k[1] in ("face", "generic")]
    res["e"] = dict(
        band_median_of_medians=float(np.median([v["median"] for k, v in e_rows
                                                if 256 < k[0] <= 1024])),
        band_min_median=float(min(v["median"] for k, v in e_rows if 256 < k[0] <= 1024)),
        low_median_of_medians=float(np.median([v["median"] for k, v in e_rows if k[0] <= 100])),
        band_re_median_of_medians=float(np.median([v["re_median"] for k, v in e_rows
                                                   if 256 < k[0] <= 1024])),
        band_re_min_median=float(min(v["re_median"] for k, v in e_rows if 256 < k[0] <= 1024)),
        first_face_generic_n2_with_median_above_0p9=next(
            (k[0] for k, v in sorted(e_rows) if v["median"] > 0.9), None))
    # (f) O/E on axis and body classes and on the low shells
    ab = [r for r in rows if r["cls"] in ("axis", "body") and 0 < r["n2"] <= 1024]
    oe_ab = np.array([r["tt_O"]/r["tt_E"] for r in ab])
    lowsh = [r for r in rows if r["n2"] <= 16]
    oe_low = np.array([r["tt_O"]/r["tt_E"] for r in lowsh])
    res["f"] = dict(axis_body_median=float(np.median(oe_ab)), axis_body_max=float(oe_ab.max()),
                    axis_body_max_at=ab[int(np.argmax(oe_ab))]["n2"],
                    low16_median=float(np.median(oe_low)), low16_max=float(oe_low.max()))
    # (g) E256 vs |B128|^2 where B dominates A at 128^3 (|n| <= 10) and cosines
    g_rows = [r for r in rows if 0 < r["n2"] <= 100 and r.get("tt_B", 0) > r.get("tt_A", 0)]
    gr = np.array([r["tt_E"]/r["tt_B"] for r in g_rows])
    g_cos = [v["median"] for k, v in cos_eb.items() if k[0] <= 100]
    g_re = [v["re_median"] for k, v in cos_eb.items() if k[0] <= 100]
    res["g"] = dict(n_class_shells=len(g_rows), ratio_median=float(np.median(gr)),
                    ratio_min=float(gr.min()), ratio_max=float(gr.max()),
                    cos_median_of_medians=float(np.median(g_cos)), cos_min=float(min(g_cos)),
                    re_cos_median_of_medians=float(np.median(g_re)), re_cos_min=float(min(g_re)))
    # (h) chi: odd over even power per shell (summed over classes), |n| <= 32
    sh = {}
    for r in rows:
        if 0 < r["n2"] <= 1024 and "sc_chiE" in r:
            sh.setdefault(r["n2"], [0.0, 0.0])
            sh[r["n2"]][0] += r["sc_chiO"]
            sh[r["n2"]][1] += r["sc_chiE"]
    oe = np.array([a/b for a, b in sh.values()])
    res["h"] = dict(chi_odd_over_even_min=float(oe.min()), median=float(np.median(oe)),
                    max=float(oe.max()))
    return res


def cmd_read(args):
    t0 = time.time()
    out = args.out
    os.makedirs(out, exist_ok=True)
    hp, hm = dump_header(args.p), dump_header(args.m)
    h1, hh = dump_header(args.one), dump_header(args.half)
    heads = dict(p=hp, m=hm, one=h1, half=hh)
    meta = {k: {kk: v[kk] for kk in ("path", "nx", "nvar", "cycle", "time", "names", "extent")}
            for k, v in heads.items()}
    log = []
    want = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz", "chi"]
    for k, v in heads.items():
        miss = [w for w in want if w not in v["names"]]
        if miss:
            raise SystemExit(f"{k}: missing {miss}")
    # 256^3: E and O of the sign pair
    n = hp["nx"][0]
    cp = metric_coeffs(hp)
    cm = metric_coeffs(hm)
    E, O = even_odd(cp, cm)
    del cp, cm
    chiP = coefficients(read_var(hp, "chi"))
    chiM = coefficients(read_var(hm, "chi"))
    sc = dict(chiE=0.5*(chiP + chiM), chiO=0.5*(chiP - chiM))
    del chiP, chiM
    log.append(f"256 read and transformed {time.time() - t0:.1f} s")
    b256, sub256, k256 = analyse(dict(E=E, O=O), n, scalars=sc)
    del E, O, sc
    log.append(f"256 analysed {time.time() - t0:.1f} s")
    # 128^3: amplitude pair
    n1 = h1["nx"][0]
    c1, ch = metric_coeffs(h1), metric_coeffs(hh)
    A, B = amp_pair(c1, ch)
    chi1 = coefficients(read_var(h1, "chi"))
    b128, sub128, k128 = analyse(dict(one=c1, half=ch, A=A, B=B), n1,
                                 scalars=dict(chi1=chi1))
    log.append(f"128 analysed {time.time() - t0:.1f} s")
    names256 = ["tt_E", "tt_O", "sc_chiE", "sc_chiO"]
    names128 = ["tt_one", "tt_half", "tt_A", "tt_B", "sc_chi1"]
    rows = merge_rows(b256.rows(names256), b128.rows(names128))
    # cosines on |n| <= 32
    kc = np.arange(-32, 33)
    s256 = {lab: subcube(sub256[lab], k256, kc) for lab in sub256}
    s128 = {lab: subcube(sub128[lab], k128, kc) for lab in sub128}
    cos_oa = cosines(s256["O"], s128["A"], kc)
    cos_eb = cosines(s256["E"], s128["B"], kc)
    cos_e1 = cosines(s256["E"], s128["one"], kc)
    cos_oe = cosines(s256["O"], s256["E"], kc)
    cos_ab = cosines(s128["A"], s128["B"], kc)
    for r in rows:
        key = (r["n2"], r["cls"])
        for nm, cc in (("cosOA", cos_oa), ("cosEB", cos_eb), ("cosE1", cos_e1),
                       ("cosOE", cos_oe), ("cosAB", cos_ab)):
            if key in cc:
                r[nm + "_med"] = cc[key]["median"]
                r[nm + "_re"] = cc[key]["re_median"]
                r[nm + "_w"] = cc[key]["wmean"]
    res = judge(rows, cos_oa, cos_eb)
    # U1 test (entry 3): is the low-shell odd part parallel to the even part?
    lo = [k for k in cos_oe if k[0] <= 36]
    res["U1"] = dict(
        cosOE_median_of_medians_n2le36=float(np.median([cos_oe[k]["median"] for k in lo])),
        cosOE_min_median_n2le36=float(min(cos_oe[k]["median"] for k in lo)),
        cosOE_re_median_of_medians_n2le36=float(np.median([cos_oe[k]["re_median"] for k in lo])),
        cosAB_median_of_medians_n2le36=float(np.median([cos_ab[k]["median"] for k in lo
                                                        if k in cos_ab])),
        cosAB_re_median_of_medians_n2le36=float(np.median([cos_ab[k]["re_median"] for k in lo
                                                           if k in cos_ab])),
        cosOE_band_median_of_medians=float(np.median([v["median"] for k, v in cos_oe.items()
                                                      if 256 < k[0] <= 1024
                                                      and k[1] in ("face", "generic")])))
    log.append(f"done {time.time() - t0:.1f} s")
    with open(os.path.join(out, "check256.json"), "w") as fp:
        json.dump(dict(meta=meta, verdicts=res, rows=rows, log=log), fp, indent=1)
    keep = ("n2", "cls", "count", "count128", "tt_E", "tt_O", "tt_one", "tt_half", "tt_A", "tt_B",
            "sc_chiE", "sc_chiO", "cosOA_med", "cosOA_re", "cosEB_med", "cosEB_re", "cosOE_med",
            "cosOE_re", "cosAB_med", "cosAB_re")
    small = [{k: r[k] for k in keep if k in r} for r in rows if r["n2"] <= 1024]
    with open(os.path.join(out, "check256_summary.json"), "w") as fp:
        json.dump(dict(meta=meta, verdicts=res, rows_n2_le_1024=small), fp, indent=0)
    print(json.dumps(res, indent=1))
    print("\n".join(log))
    figure_read(rows, res, os.path.join(out, "fig_check256"))
    figure_odd(rows, os.path.join(out, "fig_check256_odd"))


# ----------------------------------------------------------------------------- selftest
def tt_basis(n):
    """Real unit polarisation tensors e+ and ex (sum_ij e_ij^2 = 2) for the direction n."""
    k = np.asarray(n, float)/np.linalg.norm(n)
    a = np.array([1.0, 0.0, 0.0]) if abs(k[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(k, a)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(k, e1)
    return np.outer(e1, e1) - np.outer(e2, e2), np.outer(e1, e2) + np.outer(e2, e1)


def grid(n):
    x = (np.arange(n) + 0.5)*(2*np.pi/n)
    return np.meshgrid(x, x, x, indexing="ij")    # [z, y, x] order below: Z, Y, X


def synth(n, waves, scalar_waves):
    """Real fields h_ij on an n^3 cell-centred grid, [z, y, x]: TT plane waves
    (vector n, pol tensor, amplitude, phase) plus scalar waves k_i k_j f and delta_ij f."""
    Z, Y, X = grid(n)
    h = {c: np.zeros((n, n, n)) for c in COMP}
    for (vec, pol, amp, ph) in waves:
        arg = vec[0]*X + vec[1]*Y + vec[2]*Z + ph
        w = amp*np.cos(arg)
        for c in COMP:
            i, j = IDX[c]
            h[c] += pol[i, j]*w
    for (vec, a1, a2, ph) in scalar_waves:
        arg = vec[0]*X + vec[1]*Y + vec[2]*Z + ph
        k = np.asarray(vec, float)
        w = np.cos(arg)
        for c in COMP:
            i, j = IDX[c]
            h[c] += (a1*k[i]*k[j] + (a2 if i == j else 0.0))*w
    return h


def expected_power(waves):
    """Analytic TT power per (n2, class) of real TT plane waves: two vectors (+n, -n) with
    coefficient amp/2 e^{+-i ph} pol; power per vector W-sum of (amp/2)^2 pol^2 = amp^2/2
    for a unit polarisation (sum pol_ij^2 = 2). Waves on the same vector add coherently, so
    the test waves are put on distinct vectors."""
    out = {}
    seen = set()
    for (vec, pol, amp, ph) in waves:
        v = tuple(int(x) for x in vec)
        assert v not in seen and tuple(-x for x in v) not in seen, "distinct vectors only"
        seen.add(v)
        n2 = sum(x*x for x in v)
        cls = CLASSES[int(class_of(np.array(v[2]), np.array(v[1]), np.array(v[0])))]
        p = 2*(amp/2)**2*float((pol**2).sum())
        out[(n2, cls)] = out.get((n2, cls), 0.0) + p
    return out


def write_dump(path, n, names, fields, cycle=7, t=1.25):
    with open(path, "wb") as fp:
        fp.write(b"NRSFDMP2")
        fp.write(struct.pack("<7q", 1, n, n, n, len(names), cycle, 0))
        fp.write(struct.pack("<d", t))
        for nm in names:
            fp.write(nm.encode().ljust(16, b"\0"))
        fp.write(struct.pack("<4q", 0, 0, 0, 0))
        fp.write(struct.pack("<6d", 0.0, 2*np.pi, 0.0, 2*np.pi, 0.0, 2*np.pi))
        for nm in names:
            fp.write(np.ascontiguousarray(fields[nm], dtype="<f8").tobytes())


def cmd_selftest(args):
    out = args.out
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(20261204)
    nf, nc = 32, 16                       # "256" and "128" analogues
    vecs = [(i, j, k) for i in range(-6, 7) for j in range(-6, 7) for k in range(-6, 7)
            if 0 < i*i + j*j + k*k <= 36]
    # distinct vectors, no vector together with its negative
    canon = sorted({max(v, tuple(-x for x in v)) for v in vecs})
    rng.shuffle(canon)
    fixed = [(0, 0, 3), (0, 2, 2), (1, 1, 1), (1, 2, 3)]      # axis, face, body, generic
    canon = [v for v in canon if v not in fixed]
    wa_vecs = fixed[:2] + canon[:60]           # first-order TT waves (odd part)
    wb_vecs = fixed[2:] + canon[60:120]        # second-order TT waves (even part)

    def mk(vs, scale):
        w = []
        for v in vs:
            ep, ex = tt_basis(v)
            pol = (rng.normal()*ep + rng.normal()*ex)
            pol /= np.sqrt((pol**2).sum()/2.0)
            w.append((v, pol, scale*rng.uniform(0.5, 1.5), rng.uniform(0, 2*np.pi)))
        return w
    wa, wb = mk(wa_vecs, 1e-6), mk(wb_vecs, 3e-5)
    # one hand-known wave: h_xy = eps cos(3 z) has power eps^2 on shell 9 (axis)
    eps = 2e-6
    pol_xy = np.zeros((3, 3))
    pol_xy[0, 1] = pol_xy[1, 0] = 1.0
    wa[0] = ((0, 0, 3), pol_xy, eps, 0.0)
    sa = [(v, rng.normal()*1e-3, rng.normal()*1e-3, rng.uniform(0, 2*np.pi)) for v in canon[:150]]
    sb = [(v, rng.normal()*1e-4, rng.normal()*1e-4, rng.uniform(0, 2*np.pi)) for v in canon[150:300]]
    checks = {}
    files = {}
    names256 = ["phi", "Pi", "chi", "K", "gxx", "gxy", "gxz", "gyy", "gyz", "gzz",
                "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
    names128 = ["phi", "Pi", "chi", "K", "alpha", "H", "Mx", "My", "Mz", "E", "gxx", "gxy", "gxz",
                "gyy", "gyz", "gzz", "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]
    for n, names, members in ((nf, names256, (("p", 1.0, 1.0), ("m", -1.0, 1.0))),
                              (nc, names128, (("one", 1.0, 1.0), ("half", 0.5, 0.25)))):
        A = synth(n, wa, sa)
        B = synth(n, wb, sb)
        for lab, s1, s2 in members:
            f = {nm: rng.normal(size=(n, n, n)) for nm in names}
            for c in COMP:
                f["g" + c] = (1.0 if c in ("xx", "yy", "zz") else 0.0) + s1*A[c] + s2*B[c]
            f["chi"] = 1.0 + s1*synth(n, [], sa)["xx"] + s2*synth(n, [], sb)["xx"]
            path = os.path.join(out, f"synth_{lab}.dump")
            write_dump(path, n, names, f)
            files[lab] = path
    # T1 reader against nrpic.scalar_field.read_dump (synthetic and, if given, a real dump)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", "..", "..", "..", "..", "python"))
    from nrpic.scalar_field import read_dump
    t1 = 0.0
    for lab in ("p", "half"):
        ref = read_dump(files[lab])
        hd = dump_header(files[lab])
        for nm in hd["names"]:
            mine = read_var(hd, nm)                          # [z, y, x]
            t1 = max(t1, float(np.abs(mine.transpose(2, 1, 0) - ref["fields"][nm]).max()))
    checks["T1_reader_synthetic_maxabs"] = t1
    if args.real:
        ref = read_dump(args.real)
        hd = dump_header(args.real)
        t1r = 0.0
        for nm in ("gxx", "gxy", "gyz", "gzz", "chi"):
            t1r = max(t1r, float(np.abs(read_var(hd, nm).transpose(2, 1, 0)
                                       - ref["fields"][nm]).max()))
        checks["T1_reader_real_maxabs"] = t1r
        checks["T1_real_file"] = args.real
        del ref
    # the read path on the synthetic dumps
    hp, hm = dump_header(files["p"]), dump_header(files["m"])
    h1, hh = dump_header(files["one"]), dump_header(files["half"])
    E, O = even_odd(metric_coeffs(hp), metric_coeffs(hm))
    bf, subf, kf = analyse(dict(E=E, O=O), nf, nsub=7)
    c1, ch = metric_coeffs(h1), metric_coeffs(hh)
    A_, B_ = amp_pair(c1, ch)
    bc, subc, kcs = analyse(dict(A=A_, B=B_, one=c1), nc, nsub=7)
    rows = merge_rows(bf.rows(["tt_E", "tt_O"]), bc.rows(["tt_A", "tt_B", "tt_one"]))
    expA, expB = expected_power(wa), expected_power(wb)
    worst = 0.0
    leak = 0.0
    tab = []
    for r in rows:
        key = (r["n2"], r["cls"])
        for nm, ex in (("tt_O", expA), ("tt_E", expB), ("tt_A", expA), ("tt_B", expB)):
            if nm not in r:
                continue
            e = ex.get(key, 0.0)
            if e > 0:
                worst = max(worst, abs(r[nm]/e - 1.0))
            else:
                ref_scale = 1e-12    # TT power of the smallest wave is ~ 1e-13
                leak = max(leak, r[nm]/ref_scale)
        tab.append(dict(n2=r["n2"], cls=r["cls"], E=r.get("tt_E"), O=r.get("tt_O"),
                        A=r.get("tt_A"), B=r.get("tt_B"), expE=expB.get(key, 0.0),
                        expO=expA.get(key, 0.0)))
    checks["T3_T4_max_rel_dev_power"] = worst
    checks["T2_scalar_leak_rel_to_1e-12"] = leak
    # T7 hand-known wave
    r9 = [r for r in rows if r["n2"] == 9 and r["cls"] == "axis"][0]
    exp9 = expA.get((9, "axis"))
    checks["T7_axis9_O"] = r9["tt_O"]
    checks["T7_axis9_expected"] = exp9
    checks["T7_hand_eps2_plus_rest"] = dict(eps2=eps**2, rest=exp9 - eps**2)
    # T5 cosines across meshes (phase-aligned) and without the phase (control)
    kc = np.arange(-7, 8)
    cOA = cosines(subcube(subf["O"], kf, kc), subcube(subc["A"], kcs, kc), kc, n2max=36,
                  floor=1e-20)
    cEB = cosines(subcube(subf["E"], kf, kc), subcube(subc["B"], kcs, kc), kc, n2max=36,
                  floor=1e-20)
    checks["T5_cos_min"] = min(min(v["median"] for v in cOA.values()),
                               min(v["median"] for v in cEB.values()))
    checks["T5_cos_min_all_vectors"] = min(min(v["wmean"] for v in cOA.values()),
                                           min(v["wmean"] for v in cEB.values()))
    # control: without the half-cell phase the cross-mesh cosine is not 1
    Eu, Ou = even_odd({c: fftn(read_var(hp, "g" + c) - (c in ("xx", "yy", "zz")))/nf**3 for c in COMP},
                      {c: fftn(read_var(hm, "g" + c) - (c in ("xx", "yy", "zz")))/nf**3 for c in COMP})
    c1u = {c: fftn(read_var(h1, "g" + c) - (c in ("xx", "yy", "zz")))/nc**3 for c in COMP}
    chu = {c: fftn(read_var(hh, "g" + c) - (c in ("xx", "yy", "zz")))/nc**3 for c in COMP}
    Au, _ = amp_pair(c1u, chu)
    _, subfu, _ = analyse(dict(O=Ou), nf, nsub=7)
    _, subcu, _ = analyse(dict(A=Au), nc, nsub=7)
    cu = cosines(subcube(subfu["O"], kf, kc), subcube(subcu["A"], kcs, kc), kc, n2max=36,
                 floor=1e-20)
    checks["T5_control_no_phase_cos_min"] = min(v["median"] for v in cu.values())
    checks["T5_re_cos_min"] = min(min(v["re_median"] for v in cOA.values()),
                                  min(v["re_median"] for v in cEB.values()))
    checks["T5_control_no_phase_re_cos_min"] = min(v["re_median"] for v in cu.values())
    # T6 class counts against a brute-force enumeration on the 16^3 mesh
    from collections import Counter
    km = modes(nc)
    brute = Counter()
    for a in km:
        for b in km:
            for c in km:
                if a == b == c == 0:
                    continue
                s = sorted([abs(int(a)), abs(int(b)), abs(int(c))])
                if s[0] == 0 and s[1] == 0:
                    cl = "axis"
                elif s[0] == 0 and s[1] == s[2]:
                    cl = "face"
                elif s[0] == s[1] == s[2]:
                    cl = "body"
                else:
                    cl = "generic"
                brute[(int(a*a + b*b + c*c), cl)] += 1
    mine = {(r["n2"], r["cls"]): r["count128"] for r in rows if "count128" in r}
    checks["T6_count_mismatches"] = sum(1 for k in set(brute) | set(mine)
                                        if brute.get(k, 0) != mine.get(k, 0))
    checks["T6_classes_present"] = sorted({k[1] for k in mine})
    passed = (checks["T1_reader_synthetic_maxabs"] == 0.0
              and checks.get("T1_reader_real_maxabs", 0.0) == 0.0
              and checks["T3_T4_max_rel_dev_power"] < 1e-10
              and checks["T2_scalar_leak_rel_to_1e-12"] < 1e-10
              and abs(checks["T7_axis9_O"]/exp9 - 1) < 1e-10
              and checks["T5_cos_min"] > 1 - 1e-10
              and checks["T5_re_cos_min"] > 1 - 1e-10
              and checks["T5_control_no_phase_re_cos_min"] < 0.99
              and checks["T6_count_mismatches"] == 0)
    checks["PASS"] = bool(passed)
    with open(os.path.join(out, "selftest.json"), "w") as fp:
        json.dump(dict(checks=checks, rows=tab), fp, indent=1)
    for nm in files.values():
        os.remove(nm)
    print(json.dumps(checks, indent=1))
    figure_selftest(tab, checks, os.path.join(out, "fig_selftest"))
    if not passed:
        raise SystemExit("selftest FAILED")


# ----------------------------------------------------------------------------- figures
def _style():
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, "..", "..", "..", "..", "..", "..", "python"))
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    return figstyle


MARK = {"axis": "^", "face": "s", "body": "D", "generic": "o"}


def figure_selftest(tab, checks, path):
    fs = _style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.4))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.15, top=0.88, wspace=0.3)
    ax = axs[0]
    for key, col, lab in (("O", fs.PAL["red"], "O (256-analogue)"), ("E", fs.PAL["blue"], "E"),
                          ("A", fs.PAL["orange"], "A (128-analogue)"), ("B", fs.PAL["green"], "B")):
        exk = "expO" if key in ("O", "A") else "expE"
        xs = [r[exk] for r in tab if r[key] is not None and r[exk] > 0]
        ys = [r[key] for r in tab if r[key] is not None and r[exk] > 0]
        ax.loglog(xs, ys, ls="none", marker="o", ms=3, color=col, label=lab, alpha=0.7)
    lo, hi = ax.get_xlim()
    ax.loglog([lo, hi], [lo, hi], **fs.GUIDE)
    ax.set_xlabel("analytic TT power per class-shell")
    ax.set_ylabel("measured")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("synthetic pair: known answer", fontsize=10)
    ax = axs[1]
    x = [np.sqrt(r["n2"]) for r in tab if r["E"] is not None]
    dev = [abs((r["O"] or 0)/r["expO"] - 1) if r["expO"] > 0 else np.nan for r in tab if r["E"] is not None]
    dve = [abs((r["E"] or 0)/r["expE"] - 1) if r["expE"] > 0 else np.nan for r in tab if r["E"] is not None]
    leak = [max(r["O"] if r["expO"] == 0 else 0, r["E"] if r["expE"] == 0 else 0) for r in tab
            if r["E"] is not None]
    ax.semilogy(x, np.maximum(dev, 1e-17), "o", ms=3, color=fs.PAL["red"], label="|O/exp - 1|")
    ax.semilogy(x, np.maximum(dve, 1e-17), "s", ms=3, color=fs.PAL["blue"], label="|E/exp - 1|")
    ax.semilogy(x, np.maximum(leak, 1e-40), "x", ms=3, color="grey",
                label="TT power where none planted")
    ax.set_xlabel("|n|")
    ax.set_ylabel("deviation / spurious power")
    ax.legend(loc="center right", fontsize=8)
    ax.set_title(f"PASS = {checks['PASS']}; cos min {checks['T5_cos_min']:.15f}", fontsize=9)
    fs.save(fig, path)


def figure_read(rows, res, path):
    fs = _style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 3, figsize=(12.0, 7.0))
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.08, top=0.95, wspace=0.28, hspace=0.3)
    R = [r for r in rows if "tt_E" in r and r.get("count", 0) > 0]
    absn = lambda rs: np.array([np.sqrt(r["n2"]) for r in rs])

    # top left: E, O at 256 and TT(s=1) at 128 per class-shell
    ax = axs[0, 0]
    for cls in CLASSES:
        rs = [r for r in R if r["cls"] == cls]
        mk = MARK[cls]
        ax.semilogy(absn(rs), [r["tt_E"]/r["count"] for r in rs], mk, ms=2.5, color=fs.PAL["blue"],
                    alpha=0.6, label="E 256" if cls == "generic" else None)
        ax.semilogy(absn(rs), [r["tt_O"]/r["count"] for r in rs], mk, ms=2.5, color=fs.PAL["red"],
                    alpha=0.6, label="O 256" if cls == "generic" else None)
        r1 = [r for r in rs if "tt_one" in r and r.get("count128", 0) > 0]
        ax.semilogy(absn(r1), [r["tt_one"]/r["count128"] for r in r1], mk, ms=2.0,
                    color=fs.PAL["yellow"], alpha=0.5,
                    label="TT 128 (s=1)" if cls == "generic" else None)
    ax.axvline(32, **fs.MASK_LINE)
    ax.set_xlabel("|n|")
    ax.set_ylabel("TT power per vector")
    ax.legend(loc="lower right", fontsize=8, ncol=1)
    ax.set_xlim(0, 112)

    # top middle: (b) TT128/O256 on face/generic, band shaded
    ax = axs[0, 1]
    for cls in ("face", "generic", "axis", "body"):
        rs = [r for r in R if r["cls"] == cls and r.get("tt_one", 0) > 0 and r["n2"] <= 4096]
        ax.semilogy(absn(rs), [r["tt_one"]/r["tt_O"] for r in rs], MARK[cls], ms=2.5,
                    color=fs.PAL["red"] if cls in ("face", "generic") else "grey",
                    alpha=0.7, label=cls)
    ax.axvspan(16, 32, color=fs.PAL["blue"], alpha=0.1)
    ax.axhline(30, **fs.GUIDE)
    ax.axhline(10, **fs.THIN)
    ax.set_xlabel("|n|")
    ax.set_ylabel(r"TT$_{128}$(s=1) / O$_{256}$")
    ax.set_title(f"(b) band min {res['b']['min']:.3g}, median {res['b']['median']:.3g}", fontsize=10)
    ax.legend(loc="lower left", fontsize=8, ncol=2)

    # top right: (d) O/E per class
    ax = axs[0, 2]
    for cls in CLASSES:
        rs = [r for r in R if r["cls"] == cls and r["n2"] <= 4096]
        ax.semilogy(absn(rs), [r["tt_O"]/r["tt_E"] for r in rs], MARK[cls], ms=2.5,
                    color=fs.SERIES[CLASSES.index(cls) + 1 if cls != "axis" else 0], alpha=0.7,
                    label=cls)
    ax.axhline(1, **fs.REF_LINE)
    for xv in (14, 18):
        ax.axvline(xv, **fs.MASK_LINE)
    d = res["d"]["first_class_shell"]
    ttl = "none" if d is None else f"|n| = {d['absn']:.2f} ({d['cls']})"
    ax.set_title(f"(d) first face/generic O > E: {ttl}", fontsize=10)
    ax.set_xlabel("|n|")
    ax.set_ylabel(r"O$_{256}$ / E$_{256}$")
    ax.legend(loc="lower right", fontsize=8, ncol=2)

    # bottom left: (c) and (g): E256 / TT128 and E256 / B128
    ax = axs[1, 0]
    rs = [r for r in R if r["n2"] <= 1024 and r.get("tt_one", 0) > 0]
    ax.plot(absn(rs), [r["tt_E"]/r["tt_one"] for r in rs], "o", ms=2.5, color=fs.PAL["blue"],
            alpha=0.6, label=r"E$_{256}$ / TT$_{128}$(s=1)")
    ax.plot(absn(rs), [r["tt_E"]/r["tt_B"] for r in rs], "s", ms=2.5, color=fs.PAL["green"],
            alpha=0.6, label=r"E$_{256}$ / B$_{128}$")
    ax.axhspan(0.9, 1.1, color="grey", alpha=0.15)
    ax.axhline(1, **fs.REF_LINE)
    ax.set_ylim(0, 2.5)
    ax.set_xlabel("|n|")
    ax.set_ylabel("power ratio")
    ax.set_title(f"(c) max |dev| on |n|^2<=4: {res['c']['maxabs']:.3f}", fontsize=10)
    ax.legend(loc="upper left", fontsize=8)

    # bottom middle: (e) and (g) cosines
    ax = axs[1, 1]
    for nm, col, lab in (("cosOA_med", fs.PAL["red"], "O256 vs A128"),
                         ("cosEB_med", fs.PAL["blue"], "E256 vs B128")):
        rs = [r for r in R if nm in r]
        ax.plot(absn(rs), [r[nm] for r in rs], "o", ms=2.5, color=col, alpha=0.6, label=lab)
    ax.axhline(0.9, **fs.GUIDE)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("|n|")
    ax.set_ylabel("median per-vector cosine")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title("(e), (g) coherence across meshes", fontsize=10)

    # bottom right: (h) chi odd over even per shell, and (f)
    ax = axs[1, 2]
    sh = {}
    for r in R:
        if "sc_chiE" in r and r["n2"] <= 4096:
            sh.setdefault(r["n2"], [0.0, 0.0])
            sh[r["n2"]][0] += r["sc_chiO"]
            sh[r["n2"]][1] += r["sc_chiE"]
    ks = sorted(sh)
    ax.semilogy(np.sqrt(ks), [sh[k][0]/sh[k][1] for k in ks], ".", ms=3, color=fs.PAL["orange"],
                label=r"$\chi$: odd / even")
    ax.axvline(32, **fs.MASK_LINE)
    ax.set_xlabel("|n|")
    ax.set_ylabel("power ratio")
    ax.set_title(f"(h) chi odd/even, min to 32: {res['h']['chi_odd_over_even_min']:.3g}",
                 fontsize=10)
    ax.legend(loc="upper right", fontsize=8)
    fs.save(fig, path)


def figure_odd(rows, path):
    """The odd part to |n| = 32: mesh ratio A128/O256, cosines, O/E by class."""
    fs = _style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.6))
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.15, top=0.9, wspace=0.28)
    R = [r for r in rows if 0 < r["n2"] <= 1024 and "cosOA_med" in r]
    absn = lambda rs: np.array([np.sqrt(r["n2"]) for r in rs])
    ax = axs[0]
    for cls in CLASSES:
        rs = [r for r in R if r["cls"] == cls]
        ax.semilogy(absn(rs), [r["tt_A"]/r["tt_O"] for r in rs], MARK[cls], ms=2.5, alpha=0.7,
                    color=fs.PAL["red"] if cls in ("face", "generic") else "grey", label=cls)
    ax.axhline(4, **fs.GUIDE)
    ax.set_xlabel("|n|")
    ax.set_ylabel(r"A$_{128}$ / O$_{256}$ (power)")
    ax.legend(loc="upper left", fontsize=8, ncol=2)
    ax.set_title("mesh ratio of the odd part", fontsize=10)
    ax = axs[1]
    for nm, col, lab in (("cosOA_re", fs.PAL["red"], "signed O256 vs A128"),
                         ("cosOE_med", fs.PAL["blue"], "|cos| O256 vs E256"),
                         ("cosAB_med", fs.PAL["green"], "|cos| A128 vs B128")):
        rs = [r for r in R if nm in r]
        ax.plot(absn(rs), [r[nm] for r in rs], "o", ms=2.5, color=col, alpha=0.6, label=lab)
    ax.set_ylim(-1.05, 1.05)
    ax.axhline(0, **fs.THIN)
    ax.set_xlabel("|n|")
    ax.set_ylabel("median per-vector cosine")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title("is the odd part parallel to the even part?", fontsize=10)
    ax = axs[2]
    for cls in CLASSES:
        rs = [r for r in R if r["cls"] == cls]
        ax.semilogy(absn(rs), [r["tt_O"]/r["tt_E"] for r in rs], MARK[cls], ms=2.5, alpha=0.7,
                    color=fs.SERIES[0 if cls == "axis" else CLASSES.index(cls) + 1], label=cls)
    ax.axhline(1, **fs.REF_LINE)
    ax.set_xlabel("|n|")
    ax.set_ylabel(r"O$_{256}$ / E$_{256}$")
    ax.legend(loc="lower right", fontsize=8, ncol=2)
    ax.set_title("odd over even by class", fontsize=10)
    fs.save(fig, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("selftest")
    s.add_argument("--out", required=True)
    s.add_argument("--real", default=None, help="a real dump to cross-check the reader on")
    r = sp.add_parser("read")
    for k in ("p", "m", "one", "half", "out"):
        r.add_argument("--" + k, required=True)
    a = ap.parse_args()
    {"selftest": cmd_selftest, "read": cmd_read}[a.cmd](a)


if __name__ == "__main__":
    main()
