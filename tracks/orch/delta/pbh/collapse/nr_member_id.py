"""From a dump of an NR inflation member to radiation-era data in NRCOSMO2 (collapse/JOURNAL.md entry 11).

    zeta, info = reader_zeta(dump, deck, overrides)       the READER's zeta of DESIGN (2.1), box mean removed
    job = plan(n_native, box_over_rm, nmax, x_kmax=0.3)   start time and units (H_i = 1, a_i = 1)
    zf = recentre(zeta, m, centre_idx)                    zeta at the cell centres of the m^3 file mesh over
                                                          [-L/2, L/2)^3, the chosen point at the origin
    data = radiation_id.radiation_id(zf, job["L"], 1.0)   then nrcosmo2.write_data(path, data)

The whole periodic box of the member is kept: the peak keeps its environment. zeta is taken as conserved
from the end of the inflation run to the start of the radiation run (all scales of the box are outside the
Hubble radius in between); the transition to p = rho/3 is instantaneous. That is an assumption of the
program, not a result.

Start time: the data are the growing mode only for k/(a_i H_i) well below one. With the shortest carried
wave number k_max = 2 pi nmax / L_box, the start is where k_max/H_i = x_kmax (default 0.3); for the peak
scale that is 1/(H_i r_m) = x_kmax/(k_max r_m). Passing x_m instead fixes 1/(H_i r_m) directly (and
`plan` then reports k_max/H_i, which must stay below one for the data to mean anything).
"""
import os
import sys

import numpy as np
import scipy.fft as sfft

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(PBH, "..", "..", "..", ".."))


def reader_zeta(dump, deck, overrides=()):
    """The reader's zeta on the member's mesh (th1/th1_reduce.full_reader), mean removed."""
    for p in (os.path.join(PBH, "th1"), os.path.join(REPO, "python")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import th1_lib as tl
    import th1_reduce as tr
    from nrpic import scalar_field as sf
    case = tl.case_from_deck(deck, list(overrides))
    d = sf.read_dump(dump)
    f = d["fields"]
    zr, rd = tr.full_reader(case, f, d["time"])
    hb, pib = -np.mean(f["K"]) / 3.0, np.mean(f["Pi"])
    zs = -0.5 * np.log(f["chi"])
    z1 = zs - zs.mean() - (hb / pib) * (f["phi"] - f["phi"].mean())
    info = dict(time=float(d["time"]), mean_reader=float(zr.mean()), phi_e=float(rd["phi_e"]),
                rms_zetaS=float(zs.std()), rms_zeta1=float(z1.std()), hubble=float(hb))
    return zr - zr.mean(), z1, info


def plan(box_over_rm, nmax, x_kmax=0.3, x_m=None):
    """Units and start. Lengths in 1/H_i; returns r_m, L, 1/(H_i r_m), k_max/H_i, k_peakscale."""
    kmax_rm = 2.0 * np.pi * nmax / box_over_rm
    if x_m is None:
        x_m = x_kmax / kmax_rm
    r_m = 1.0 / x_m
    return dict(x_m=x_m, r_m=r_m, L=box_over_rm * r_m, kmax_over_H=kmax_rm * x_m, kmax_rm=kmax_rm,
                a_entry_rm_coordinate=r_m)


def recentre(zeta, m, centre_idx, nkeep=None, workers=8):
    """zeta(x_c + X_j), X_j = (j + 1/2) L/m - L/2: the point `centre_idx` (index units of the input mesh,
    sub-cell allowed) at the origin of the file mesh, by Fourier interpolation. Modes with any |n_i| above
    min(n, m)/2 - 1 are dropped (the Nyquist planes); `nkeep` keeps only |n| <= nkeep."""
    n = zeta.shape[0]
    fk = sfft.fftn(zeta, workers=workers)
    c = min(n, m) // 2 - 1
    idx_s = np.r_[0:c + 1, n - c:n]
    idx_d = np.r_[0:c + 1, m - c:m]
    nn = np.r_[0:c + 1, -c:0].astype(float)
    sub = fk[np.ix_(idx_s, idx_s, idx_s)]
    ph = [np.exp(2j * np.pi * nn * (centre_idx[a] / n + 0.5 / m - 0.5)) for a in range(3)]
    sub = sub * ph[0][:, None, None] * ph[1][None, :, None] * ph[2][None, None, :]
    if nkeep is not None:
        n2 = nn[:, None, None] ** 2 + nn[None, :, None] ** 2 + nn[None, None, :] ** 2
        sub = np.where(n2 <= nkeep * nkeep, sub, 0.0)
    out = np.zeros((m, m, m), complex)
    out[np.ix_(idx_d, idx_d, idx_d)] = sub
    return sfft.ifftn(out, workers=workers).real * (m / n) ** 3


def shell_power(zeta):
    """Variance per integer shell |n| (rounded), normalised to the total."""
    n = zeta.shape[0]
    fk = np.abs(np.fft.fftn(zeta - zeta.mean())) ** 2
    f = np.fft.fftfreq(n, 1.0 / n)
    r = np.rint(np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)).astype(int)
    p = np.bincount(r.ravel(), weights=fk.ravel())
    return p / p.sum()


def static_levels(L, nroot, nblock, nlev):
    """Nested static levels about the origin, each 4 blocks of the level wide (so level l has half width
    L/2^(l+1)): list of (level, half width, spacing). Edges are placed 2 per cent inside the block faces."""
    out = []
    for lev in range(1, nlev + 1):
        half = L / 2 ** (lev + 1)
        out.append((lev, half, L / (nroot * 2 ** lev)))
    return out


def deck_text(template, L, nroot, nblock, levels, id_file, basename, tlim, finder_radius, finder_start):
    """The F6 deck with this box, root mesh, levels and file (text substitution on decks/f6_peak.athinput)."""
    out, skip = [], False
    for line in open(template):
        s = line.strip()
        if s.startswith("<refinement") and s[11:12].isdigit():
            skip = True
            continue
        if skip:
            if s.startswith("<"):
                skip = False
            else:
                continue
        key = s.split("=")[0].strip() if "=" in s else ""
        rep = {"x1min": -L / 2, "x2min": -L / 2, "x3min": -L / 2, "x1max": L / 2, "x2max": L / 2, "x3max": L / 2}
        if key in rep:
            line = f"{key:<9} = {rep[key]!r}\n"
        elif key in ("nx1", "nx2", "nx3"):
            line = f"{key:<9} = {nroot if not out_has(out, '<meshblock>') else nblock}\n"
        elif key == "id_file":
            line = f"id_file      = {id_file}\n"
        elif key == "basename":
            line = f"basename  = {basename}\n"
        elif key == "tlim":
            line = f"tlim       = {tlim!r}\n"
        elif key == "initial_radius_0":
            line = f"initial_radius_0  = {finder_radius!r}\n"
        elif key == "start_time_0":
            line = f"start_time_0      = {finder_start!r}\n"
        elif key == "max_nmb_per_rank":
            line = "max_nmb_per_rank = 400\n"
        if s == "<time>":
            for lev, half, _ in levels:
                e = 0.98 * half
                out.append(f"<refinement{lev}>\nlevel = {lev}\n" + "".join(
                    f"x{a}min = {-e!r}\nx{a}max = {e!r}\n" for a in (1, 2, 3)) + "\n")
        out.append(line)
    return "".join(out)


def out_has(lines, tag):
    return any(l.strip() == tag for l in lines)
