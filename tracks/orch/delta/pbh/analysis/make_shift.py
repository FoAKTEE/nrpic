"""Shell table of the amplitude shift (source item S6): DESIGN.md (3.1), (3.2), section 7.1.

Collective variable at the centre x_c: nu = Y(x_c)/sigma_Y with
    Y(x) = L^(-3/2) sum_H 2 Re[ K(k_n r_0) c_n e^{i k_n.x} ],     c_n = Re(X_q) A_n + i Im(X_q) B_n,
    sigma_Y^2 = L^-3 sum_H 2 K^2 |X_q|^2,
K = Gbar = 4 j2 (volume-averaged linear compaction; `kernel="gbar"`) or 1 (one-point zeta, test I3; `"one"`),
X_q the complex shell factor of zeta at the reading time, H the hemisphere mode set of the code
(python/nrpic/scalar_field.py mode_set). The file has rows  |n|^2  a_q  b_q  with
    a_q = K_q Re X_q L^(-3/2)/sigma_Y,     b_q = K_q Im X_q L^(-3/2)/sigma_Y,     sum_H 2 (a_q^2 + b_q^2) = 1,
so that nu = sum_H 2 Re[ (a_q A_n + i b_q B_n) e^{i k_n.x_c} ] and the shift is A_n += s a_q e^{-i k_n.x_c},
B_n += -i s b_q e^{-i k_n.x_c}  (nu -> nu + s exactly).

Checked independently of DESIGN.md (JOURNAL.md entry 1): with A = (a1 + i a2)/sqrt 2, B = (b1 + i b2)/sqrt 2,
Y(0) = L^(-3/2) sum sqrt2 K [Re X a1 - Im X b2], var = L^-3 sum 2 K^2 |X|^2, and z -> z + s u_0 is (3.2).

CLI:  python make_shift.py --modes FILE --length L --r0 R0 --nmax2 M [--sign -1] [--kernel gbar|one] --out FILE
(the mode file's columns n2, Re, Im are taken as X_q up to `--sign`; the shell factor of zeta at N_f is minus the
lockstep R_q(N_f) of the run's .modes record, DESIGN 3.2 [TO VERIFY against the reader's sign on a run, test I2]).
"""
import argparse
import hashlib

import numpy as np
from scipy.special import spherical_jn

J2_MAX = 3.3420936564      # argument of the maximum of j2: r_0 = J2_MAX/k_p for a narrow peak


def mode_set(nmax2):
    """Hemisphere wave vectors with 0 < |n|^2 <= nmax2 in the order of the code (twin: python/nrpic/
    scalar_field.py mode_set; reimplemented so that this file has no import outside numpy/scipy; the two are
    compared in the tests)."""
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    r = np.arange(-nmax, nmax + 1)
    nx, ny, nz = np.meshgrid(np.arange(0, nmax + 1), r, r, indexing="ij")
    n = np.stack([nx.ravel(), ny.ravel(), nz.ravel()], axis=1).astype(np.int64)
    n2 = (n * n).sum(axis=1)
    hemi = (n[:, 0] > 0) | ((n[:, 0] == 0) & (n[:, 1] > 0)) | ((n[:, 0] == 0) & (n[:, 1] == 0) & (n[:, 2] > 0))
    keep = hemi & (n2 >= 1) & (n2 <= nmax2)
    return n[keep], n2[keep]


def shift_table(n2_shell, x_shell, length, r0, nmax2, kernel="gbar"):
    """dict(n2, a, b, sigma_y, mult, kern): per-shell table for the shells of the mode set (0 < |n|^2 <= nmax2).
    n2_shell, x_shell: the shells of the input and their complex X_q (every shell of the mode set must be there)."""
    n2_shell = np.asarray(n2_shell, np.int64)
    x_shell = np.asarray(x_shell, complex)
    _, n2m = mode_set(nmax2)
    shells, mult = np.unique(n2m, return_counts=True)
    pos = {int(v): i for i, v in enumerate(n2_shell)}
    missing = [int(v) for v in shells if int(v) not in pos]
    if missing:
        raise ValueError(f"shells of the mode set missing from the input: {missing[:8]} ...")
    x = x_shell[[pos[int(v)] for v in shells]]
    q = np.sqrt(shells.astype(float))
    if kernel == "gbar":
        kern = 4.0 * spherical_jn(2, 2.0 * np.pi * q * r0 / length)
    elif kernel == "one":
        kern = np.ones_like(q)
    else:
        raise ValueError(kernel)
    var = float(np.sum(mult * 2.0 * kern ** 2 * np.abs(x) ** 2)) / length ** 3
    sig = np.sqrt(var)
    a = kern * x.real * length ** -1.5 / sig
    b = kern * x.imag * length ** -1.5 / sig
    norm = float(np.sum(mult * 2.0 * (a * a + b * b)))
    if abs(norm - 1.0) > 1e-12:
        raise ArithmeticError(f"normalisation {norm!r}")
    return dict(n2=shells, a=a, b=b, sigma_y=sig, mult=mult, kern=kern, norm=norm)


def write_shift_file(path, tab, header=""):
    """Rows |n|^2 a_q b_q with 17 significant digits; returns the sha256 of the file."""
    with open(path, "w") as fp:
        for line in header.splitlines():
            fp.write("# " + line + "\n")
        fp.write("# n2  a_q  b_q   (sum over the hemisphere mode set of 2 (a_q^2 + b_q^2) = 1)\n")
        for m, a, b in zip(tab["n2"], tab["a"], tab["b"]):
            fp.write(f"{int(m)} {a:.17e} {b:.17e}\n")
    with open(path, "rb") as fp:
        return hashlib.sha256(fp.read()).hexdigest()


def read_shift_file(path):
    d = np.atleast_2d(np.loadtxt(path))
    return dict(n2=d[:, 0].astype(np.int64), a=d[:, 1], b=d[:, 2])


def per_mode(tab, n2_modes):
    """a_n, b_n for an array of |n|^2 of wave vectors, from the shell table."""
    idx = np.searchsorted(tab["n2"], n2_modes)
    if np.any(tab["n2"][idx] != n2_modes):
        raise ValueError("a wave vector's shell is not in the table")
    return tab["a"][idx], tab["b"][idx]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--modes", required=True, help="text rows n2 Re Im [...] of the shell factor")
    ap.add_argument("--length", type=float, required=True)
    ap.add_argument("--r0", type=float, required=True)
    ap.add_argument("--nmax2", type=int, required=True)
    ap.add_argument("--sign", type=float, default=1.0)
    ap.add_argument("--kernel", default="gbar", choices=["gbar", "one"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    d = np.atleast_2d(np.loadtxt(a.modes))
    tab = shift_table(d[:, 0].astype(np.int64), a.sign * (d[:, 1] + 1j * d[:, 2]), a.length, a.r0, a.nmax2, a.kernel)
    sha = write_shift_file(a.out, tab, header=f"make_shift.py modes={a.modes} length={a.length!r} r0={a.r0!r} "
                           f"nmax2={a.nmax2} sign={a.sign} kernel={a.kernel} sigma_Y={tab['sigma_y']!r}")
    print(f"sigma_Y = {tab['sigma_y']:.12e}  shells = {tab['n2'].size}  sha256 = {sha}")


if __name__ == "__main__":
    main()
