"""The three variables of techpaper Sec. 1 from one dump of the code:

    zeta_S    = -(1/2) ln(chi/<chi>)                                     (the NR slice)
    delta phi = phi - <phi>
    zeta      = zeta_S + Delta N_bg(phi, y = -3 Pi/K; phi_e) - <.>         (DESIGN (2.1), Track E's G3 reader)

Delta N_bg is Track E's map, used unchanged from the recorded copy `analysis/track_e/` (zv_lib.efolds_to_surface,
fixed-step RK4 in e-folds with a Newton last step; zeta_table.table_map, the table along the box's own relation).
Added here: the potential `potential = table` of the M1 decks (zv_lib has the inflection potential only), and the
end surface phi_e = the lockstep background of the dump advanced to N_end e-folds after N*.
zeta_1 = zeta_S - (H/Pi_b) delta phi is the first-order reader, kept only for comparison.
"""
import os
import sys

import numpy as np
from scipy.interpolate import CubicHermiteSpline

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis", "track_e", "g3", "zeta_verify", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "analysis", "track_e", "g3"))
import zv_lib as Z  # noqa: E402
import zeta_table as ZT  # noqa: E402


def deck_value(path, block, key):
    cur = None
    with open(path) as fh:
        for line in fh:
            t = line.split("#", 1)[0].strip()
            if t.startswith("<"):
                cur = t.strip("<>")
            elif "=" in t and cur == block:
                k, v = (u.strip() for u in t.split("=", 1))
                if k == key:
                    return v
    raise KeyError(f"{block}/{key}")


class TablePotential:
    """V = v_offset + table(phi) of `potential = table` (file: phi, V - V0, dV/dphi). The cubic Hermite
    interpolant of the two columns; L = dln V/dphi from it. Double precision."""

    def __init__(self, table_file, v_offset):
        t = np.loadtxt(table_file)
        o = np.argsort(t[:, 0])
        self.phi = t[o, 0]
        self.spl = CubicHermiteSpline(self.phi, t[o, 1] + v_offset, t[o, 2], extrapolate=False)
        self.dspl = self.spl.derivative()
        self.lo, self.hi = float(self.phi[0]), float(self.phi[-1])

    def V(self, phi):
        return self.spl(np.asarray(phi, float))

    def dV(self, phi):
        return self.dspl(np.asarray(phi, float))

    def L(self, phi):
        p = np.asarray(phi, float)
        v = self.spl(p)
        if np.any(~np.isfinite(v)):
            raise ValueError(f"phi outside the potential table [{self.lo}, {self.hi}]: "
                             f"{np.nanmin(p)} .. {np.nanmax(p)}")
        z = np.zeros_like(p)
        return self.dspl(p) / v, z, z


def potential_of_deck(deck, root):
    kind = deck_value(deck, "scalar_field", "potential")
    if kind == "inflection":
        return Z.Inflection(float(deck_value(deck, "scalar_field", "lambda")),
                            float(deck_value(deck, "scalar_field", "vev"))), np.longdouble
    if kind == "table":
        tf = deck_value(deck, "scalar_field", "table_file")
        if not os.path.isabs(tf):
            tf = os.path.join(root, tf)
        return TablePotential(tf, float(deck_value(deck, "scalar_field", "v_offset"))), np.float64
    raise ValueError(kind)


def background_of_dump(dump):
    """Lockstep background (phi_b, Pi_b, ln_a, H) written next to the dump (.modes header)."""
    h = Z.read_modes_header(dump.replace(".dump", ".modes"))
    return h["phi_b"], h["Pi_b"], h["ln_a"], h["H"]


def read_fields(dump):
    f, head = Z.read_dump(dump)
    return f, head


def simple_variables(f):
    chi = f["chi"]
    lnchi = np.log(chi)
    zs = -0.5 * (lnchi - lnchi.mean())
    dphi = f["phi"] - f["phi"].mean()
    return zs, dphi


def zeta_first_order(f, zs=None, dphi=None):
    if zs is None:
        zs, dphi = simple_variables(f)
    hub = -f["K"].mean() / 3.0
    return zs - (hub / f["Pi"].mean()) * dphi


def zeta_reader(f, pot, dtype, bg, n_end, h_bg=1e-3, h_cell=2e-3, nu=4097, nw=7):
    """zeta of DESIGN (2.1). bg = (phi_b, Pi_b, ln_a, H) of the dump; n_end in e-folds after N*.
    Returns (zeta, info). zeta_S uses <ln chi> (techpaper Eq. (zetaS))."""
    phi_b, pi_b, lna, hub = bg
    y_b = dtype(pi_b) / dtype(hub)
    phi_e, y_e = Z.integrate_to_N(pot, dtype(phi_b), y_b, dtype(n_end - lna), h_bg, dtype=dtype)
    y = -3.0 * f["Pi"] / f["K"]

    def map_fn(p, v):
        return np.asarray(Z.efolds_to_surface(pot, p, v, phi_e, h_cell, dtype=dtype), dtype=float)

    dn, info = ZT.table_map(map_fn, f["phi"], y, nu=nu, nw=nw)
    dn = dn.reshape(f["phi"].shape)
    zs, _ = simple_variables(f)
    zeta = zs + dn - dn.mean()
    info.update(phi_e=float(phi_e), y_e=float(y_e), n_end=float(n_end), ln_a=float(lna),
                dn_mean=float(dn.mean()), dn_bg=float(n_end - lna), dn_rms=float(dn.std()))
    return zeta, info
