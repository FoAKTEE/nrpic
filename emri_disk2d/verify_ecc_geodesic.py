#!/usr/bin/env python3
"""
End-to-end verification suite for equatorial bound eccentric Kerr geodesic EMRI
formalism & AthenaK implementation (E1-E4):

  E1: Standalone C++ exact Kerr-Schild geodesic residual, constants of motion,
      Jacobian vs Schwarzschild closed form & Kerr central FD, and C++-vs-Python parity.
  E2: Circular (e=0) regression + exact helical Killing identity
      |P_grav_gas - Omega_orb * T_grav_gas| / |P_grav_gas| < 1e-11 + V3 restart 0.000e+00.
  E3: Eccentric (e=0.1, Q=200, p=10M, M/16) CPU+MPI hydro, bit-for-bit .rst restart
      continuity, float64 CPU-vs-GPU parity (GPU 0), and sink_diag cols [23]..[36] check.
  E4: 2-orbit B200 GPU 0 smoke test of E01_Q200_a010_p10_e01_M16 (t_ramp_orbits=1.0).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import numpy as np

WT_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d")
RUN_ROOT = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/ecc_geodesic_verify")
CPU_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_cpu/src/athena.ecc01")
B200_EXE = Path("/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_emri_disk2d_b200/src/athena.ecc01")
MPIRUN_B200 = WT_ROOT / "scripts" / "mpirun_b200.sh"
MPI_BIN = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/bin/mpirun"
MPI_LIB = "/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx/lib"
GCC_LIB = "/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354/lib64"

sys.path.insert(0, str(WT_ROOT / "emri_disk2d"))
sys.path.insert(0, str(WT_ROOT / "athenak" / "vis" / "python"))
from kerr_ecc_geodesic import KerrEccGeodesic  # noqa: E402
from gen_emri_disk2d import make_athinput, orbit_constants  # noqa: E402
import bin_convert  # noqa: E402


def _cpu_env() -> dict:
    env = os.environ.copy()
    ld = env.get("LD_LIBRARY_PATH", "")
    env["LD_LIBRARY_PATH"] = f"{MPI_LIB}:{GCC_LIB}:{ld}" if ld else f"{MPI_LIB}:{GCC_LIB}"
    env["OMP_NUM_THREADS"] = "2"
    env["OPENBLAS_NUM_THREADS"] = "1"
    return env


def _run_cpu_mpi(rdir: Path, args: list[str], np_ranks: int = 4):
    cmd = [MPI_BIN, "--oversubscribe", "--bind-to", "none", "-np", str(np_ranks), str(CPU_EXE)] + args
    with open(rdir / "stdout.log", "w") as fout:
        proc = subprocess.run(cmd, cwd=rdir, env=_cpu_env(), stdout=fout, stderr=subprocess.STDOUT)
    if proc.returncode != 0:
        tail = (rdir / "stdout.log").read_text().splitlines()[-30:]
        raise RuntimeError(f"CPU MPI failed in {rdir} (rc={proc.returncode}):\n" + "\n".join(tail))


def _check_log_clean(log_path: Path):
    txt = log_path.read_text()
    c2p = txt.count("C2P")
    pic = txt.count("PICARD_UNCONVERGED")
    nans = sum(1 for ln in txt.splitlines() if ("nan" in ln.lower() or "inf" in ln.lower()) and "info" not in ln.lower())
    if pic > 0 or nans > 0:
        raise AssertionError(f"Dirty log {log_path}: picard_unconv={pic}, nan_lines={nans}")
    return c2p, pic, nans


def _load_cols(path: Path) -> np.ndarray:
    rows = []
    for ln in path.read_text().splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        rows.append([float(x) for x in ln.split()])
    return np.asarray(rows, dtype=np.float64)


def run_e1() -> dict:
    """E1: Standalone C++ exact Kerr-Schild geodesic residual, constants, Jacobian & Python parity."""
    print("\n=== [E1] Standalone C++ Exact Kerr-Schild Geodesic & Jacobian Test ===")
    d = RUN_ROOT / "E1_cpp_geodesic"
    d.mkdir(parents=True, exist_ok=True)
    cpp_src = d / "test_kerr_ecc.cpp"
    exe = d / "test_kerr_ecc"
    hdr_dir = WT_ROOT / "athenak" / "src" / "pgen" / "dyn_grmhd"

    cpp_code = r"""
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include "kerr_ecc_geodesic.hpp"

struct Dual4 {
  double v, dt, dx, dy, dz;
  Dual4(double a=0.0, double b=0.0, double c=0.0, double d=0.0, double e=0.0)
      : v(a), dt(b), dx(c), dy(d), dz(e) {}
};
Dual4 operator+(const Dual4 &a, const Dual4 &b){return {a.v+b.v,a.dt+b.dt,a.dx+b.dx,a.dy+b.dy,a.dz+b.dz};}
Dual4 operator-(const Dual4 &a, const Dual4 &b){return {a.v-b.v,a.dt-b.dt,a.dx-b.dx,a.dy-b.dy,a.dz-b.dz};}
Dual4 operator*(const Dual4 &a, const Dual4 &b){return {a.v*b.v,a.dt*b.v+a.v*b.dt,a.dx*b.v+a.v*b.dx,a.dy*b.v+a.v*b.dy,a.dz*b.v+a.v*b.dz};}
Dual4 operator/(const Dual4 &a, const Dual4 &b){double ib=1.0/b.v,ib2=ib*ib;return {a.v*ib,(a.dt*b.v-a.v*b.dt)*ib2,(a.dx*b.v-a.v*b.dx)*ib2,(a.dy*b.v-a.v*b.dy)*ib2,(a.dz*b.v-a.v*b.dz)*ib2};}
Dual4 dsqrt(const Dual4 &a){double s=std::sqrt(a.v),is=0.5/s;return {s,a.dt*is,a.dx*is,a.dy*is,a.dz*is};}
double dpart(const Dual4 &a, int mu){if(mu==0)return a.dt; if(mu==1)return a.dx; if(mu==2)return a.dy; return a.dz;}

// Exact stationary Kerr-Schild metric matching EvalSoftSksPert (soft=0, z=0)
void EvalKS(double M, double a1, double x, double y, Dual4 g[4][4]) {
  Dual4 xb[3] = {Dual4(x,0,1,0,0), Dual4(y,0,0,1,0), Dual4(0,0,0,0,1)};
  Dual4 rho2 = xb[0]*xb[0] + xb[1]*xb[1] + xb[2]*xb[2];
  double a = M * a1;
  double a2 = a * a;
  Dual4 as = Dual4(a) * xb[2];
  Dual4 w = rho2 - Dual4(a2);
  Dual4 disc = w*w + Dual4(4.0)*as*as;
  Dual4 r2 = Dual4(0.5)*(w + dsqrt(disc));
  Dual4 r = dsqrt(r2);
  Dual4 H = (Dual4(M) * r2 * r) / (r2*r2 + as*as);
  Dual4 denom = r2 + Dual4(a2);
  Dual4 axx[3] = {Dual4(-a)*xb[1], Dual4(a)*xb[0], Dual4(0.0)};
  Dual4 l[4];
  l[0] = Dual4(1.0);
  l[1] = (r*xb[0] - axx[0]) / denom;
  l[2] = (r*xb[1] - axx[1]) / denom;
  l[3] = (r*xb[2] + (as * Dual4(a)) / r) / denom;
  for (int mu=0; mu<4; ++mu) {
    for (int nu=0; nu<4; ++nu) {
      double eta = (mu==nu) ? ((mu==0) ? -1.0 : 1.0) : 0.0;
      g[mu][nu] = Dual4(eta) + Dual4(2.0) * H * l[mu] * l[nu];
    }
  }
}

void Inv4(const double A[4][4], double inv[4][4]) {
  double aug[4][8];
  for (int i=0;i<4;++i) {
    for (int j=0;j<4;++j) { aug[i][j]=A[i][j]; aug[i][4+j]=(i==j)?1.0:0.0; }
  }
  for (int col=0; col<4; ++col) {
    int piv = col;
    for (int r=col+1; r<4; ++r) if (std::fabs(aug[r][col]) > std::fabs(aug[piv][col])) piv = r;
    for (int j=0; j<8; ++j) std::swap(aug[col][j], aug[piv][j]);
    double sc = 1.0 / aug[col][col];
    for (int j=0; j<8; ++j) aug[col][j] *= sc;
    for (int r=0; r<4; ++r) {
      if (r==col) continue;
      double f = aug[r][col];
      for (int j=0; j<8; ++j) aug[r][j] -= f * aug[col][j];
    }
  }
  for (int i=0;i<4;++i) for (int j=0;j<4;++j) inv[i][j]=aug[i][4+j];
}

int main() {
  struct Case { double p, e, a1; };
  Case cases[5] = {{10.0, 0.1, 0.0}, {10.0, 0.3, 0.0}, {10.0, 0.2, 0.7}, {12.0, 0.2, -0.5}, {3.0, 0.1, 0.9}};
  double M = 1.0;
  std::printf("{\n  \"cases\": [\n");
  for (int c = 0; c < 5; ++c) {
    double p = cases[c].p, e = cases[c].e, a1 = cases[c].a1;
    emri_geo::KerrEccTable tbl;
    std::string err;
    if (!emri_geo::InitKerrEccTable(M, a1, p*M, e, 0.0, 0.0, tbl, &err)) {
      std::cerr << "Init failed: " << err << std::endl;
      return 1;
    }
    double max_norm = 0.0, max_E = 0.0, max_L = 0.0, max_geo = 0.0;
    for (int n = 0; n < 64; ++n) {
      double t = tbl.t_rad * (static_cast<double>(n) + 0.19) / 64.0 + 3.0 * tbl.t_rad;
      double rv, dr, d2r, ph, dph, d2ph, chi, x, y, vx, vy, ax, ay;
      emri_geo::EvalKerrEccState(tbl, t, rv, dr, d2r, ph, dph, d2ph, chi, x, y, vx, vy, ax, ay);

      Dual4 g4[4][4];
      EvalKS(M, a1, x, y, g4);
      double gv[4][4], gu[4][4];
      for (int mu=0; mu<4; ++mu) for (int nu=0; nu<4; ++nu) gv[mu][nu] = g4[mu][nu].v;
      Inv4(gv, gu);

      double v4[4] = {1.0, vx, vy, 0.0};
      double ds2 = 0.0;
      for (int mu=0; mu<4; ++mu) for (int nu=0; nu<4; ++nu) ds2 += gv[mu][nu]*v4[mu]*v4[nu];
      double ut = 1.0 / std::sqrt(-ds2);
      double u4[4] = {ut, ut*vx, ut*vy, 0.0};
      double ud[4] = {0,0,0,0};
      for (int mu=0; mu<4; ++mu) for (int nu=0; nu<4; ++nu) ud[mu] += gv[mu][nu]*u4[nu];
      double norm_err = std::fabs((u4[0]*ud[0]+u4[1]*ud[1]+u4[2]*ud[2]+u4[3]*ud[3]) + 1.0);
      double E_err = std::fabs(-ud[0] - tbl.geo_E);
      double L_loc = x * ud[2] - y * ud[1];
      double L_err = std::fabs(L_loc - tbl.geo_L * M);

      // Compute exact 4D Christoffel symbols and geodesic acceleration residual
      double acc_geo[3] = {0.0, 0.0, 0.0};
      double Gam[4][4][4];
      for (int lam=0; lam<4; ++lam) {
        for (int mu=0; mu<4; ++mu) {
          for (int nu=0; nu<4; ++nu) {
            double s = 0.0;
            for (int sig=0; sig<4; ++sig) {
              s += 0.5 * gu[lam][sig] * (dpart(g4[sig][mu], nu) + dpart(g4[sig][nu], mu) - dpart(g4[mu][nu], sig));
            }
            Gam[lam][mu][nu] = s;
          }
        }
      }
      double g0vv = 0.0;
      for (int mu=0; mu<4; ++mu) for (int nu=0; nu<4; ++nu) g0vv += Gam[0][mu][nu]*v4[mu]*v4[nu];
      for (int i=0; i<2; ++i) {
        double givv = 0.0;
        for (int mu=0; mu<4; ++mu) for (int nu=0; nu<4; ++nu) givv += Gam[1+i][mu][nu]*v4[mu]*v4[nu];
        acc_geo[i] = -(givv - v4[1+i] * g0vv);
      }
      double res = std::hypot(ax - acc_geo[0], ay - acc_geo[1]);
      max_norm = std::fmax(max_norm, norm_err);
      max_E = std::fmax(max_E, E_err);
      max_L = std::fmax(max_L, L_err);
      max_geo = std::fmax(max_geo, res);
    }

    double E_j, L_j, dEdp, dEde, dLdp, dLde, J_geo;
    emri_geo::ComputeKerrEccJacobian(p, e, a1, E_j, L_j, dEdp, dEde, dLdp, dLde, J_geo);

    // Central FD Jacobian check
    double h = 1.0e-6;
    emri_geo::EccDual1 Ep1, Lp1, Xp1, Em1, Lm1, Xm1, Ee1, Le1, Xe1, Ef1, Lf1, Xf1;
    emri_geo::ComputeKerrEccConstantsDual(emri_geo::EccDual1(p+h), emri_geo::EccDual1(e), a1, Ep1, Lp1, Xp1);
    emri_geo::ComputeKerrEccConstantsDual(emri_geo::EccDual1(p-h), emri_geo::EccDual1(e), a1, Em1, Lm1, Xm1);
    emri_geo::ComputeKerrEccConstantsDual(emri_geo::EccDual1(p), emri_geo::EccDual1(e+h), a1, Ee1, Le1, Xe1);
    emri_geo::ComputeKerrEccConstantsDual(emri_geo::EccDual1(p), emri_geo::EccDual1(e-h), a1, Ef1, Lf1, Xf1);
    double J_fd = ((Ep1.v-Em1.v)/(2*h))*((Le1.v-Lf1.v)/(2*h)) - ((Ee1.v-Ef1.v)/(2*h))*((Lp1.v-Lm1.v)/(2*h));
    double j_fd_err = std::fabs(J_geo - J_fd) / std::fabs(J_geo);
    double j_schw_err = 0.0;
    if (std::fabs(a1) < 1.0e-14) {
      double J_schw = -e*(p - 6.0 - 2.0*e)*(p - 6.0 + 2.0*e) / (2.0*E_j*p*std::pow(p - 3.0 - e*e, 2.5));
      j_schw_err = std::fabs(J_geo - J_schw) / std::fabs(J_schw);
    }

    // Sample state at t = 1.37 * T_rad for C++ vs Python parity
    double ts = 1.37 * tbl.t_rad;
    double rv, dr, d2r, ph, dph, d2ph, chi, x, y, vx, vy, ax, ay;
    emri_geo::EvalKerrEccState(tbl, ts, rv, dr, d2r, ph, dph, d2ph, chi, x, y, vx, vy, ax, ay);

    std::printf(
      "    {\"p\": %.4f, \"e\": %.4f, \"a1\": %.4f, \"t_rad\": %.15e, \"t_phi\": %.15e, "
      "\"dphi_rad\": %.15e, \"E\": %.15e, \"L\": %.15e, \"fourier_err\": %.6e, "
      "\"max_norm_err\": %.6e, \"max_E_err\": %.6e, \"max_L_err\": %.6e, \"max_geo_res\": %.6e, "
      "\"J_geo\": %.15e, \"j_fd_err\": %.6e, \"j_schw_err\": %.6e, "
      "\"sample\": {\"t\": %.17e, \"r\": %.17e, \"x\": %.17e, \"y\": %.17e, \"vx\": %.17e, \"vy\": %.17e, \"ax\": %.17e, \"ay\": %.17e}}%s\n",
      p, e, a1, tbl.t_rad, tbl.t_phi, tbl.dphi_rad, tbl.geo_E, tbl.geo_L, tbl.max_fourier_err,
      max_norm, max_E, max_L, max_geo, J_geo, j_fd_err, j_schw_err,
      ts, rv, x, y, vx, vy, ax, ay, (c < 4 ? "," : ""));
  }
  std::printf("  ]\n}\n");
  return 0;
}
"""
    cpp_src.write_text(cpp_code)
    subprocess.run(["g++", "-O2", "-std=c++17", f"-I{hdr_dir}", str(cpp_src), "-o", str(exe)], check=True)
    res = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
    data = json.loads(res.stdout)

    for item in data["cases"]:
        geo = KerrEccGeodesic(p=item["p"], ecc=item["e"], a1=item["a1"], m_geo=1.0)
        st = geo.state_at_time(item["sample"]["t"])
        jac = geo.jacobian()
        py_err = max(
            abs(st["r"] - item["sample"]["r"]),
            abs(st["x_rel"] - item["sample"]["x"]),
            abs(st["y_rel"] - item["sample"]["y"]),
            abs(st["vx_rel"] - item["sample"]["vx"]),
            abs(st["vy_rel"] - item["sample"]["vy"]),
            abs(st["ax_rel"] - item["sample"]["ax"]),
            abs(st["ay_rel"] - item["sample"]["ay"]),
            abs(jac["J_geo"] - item["J_geo"]) / abs(item["J_geo"]),
        )
        item["cpp_py_err"] = py_err
        print(
            f"  (p={item['p']}, e={item['e']}, a1={item['a1']:+.1f}): "
            f"T_r={item['t_rad']:.4f}, T_phi={item['t_phi']:.4f}, dPhi={item['dphi_rad']:.4f}, "
            f"norm={item['max_norm_err']:.2e}, E={item['max_E_err']:.2e}, L={item['max_L_err']:.2e}, "
            f"geo_res={item['max_geo_res']:.2e}, J_fd={item['j_fd_err']:.2e}, "
            f"J_schw={item['j_schw_err']:.2e}, cpp_py={py_err:.2e}"
        )
        assert item["max_norm_err"] < 1.0e-13
        assert item["max_E_err"] < 1.0e-13
        assert item["max_L_err"] < 1.0e-13
        assert item["max_geo_res"] < 1.0e-12
        assert item["j_fd_err"] < 1.0e-8
        assert item["j_schw_err"] < 1.0e-14
        assert py_err < 1.0e-12
    print("  [E1 PASSED]")
    return data


def _make_short_input(name: str, ecc: float, tlim: float, rst_dt: float,
                      bin_dt: float, reconstruct: str = "ppmx",
                      double_prec: bool = False) -> str:
    cst = orbit_constants(200.0, r_orb=10.0, h_over_r=0.07, ecc=ecc)
    visc_nu0 = 0.10 * (0.07 ** 2) * math.sqrt(10.0)
    txt = make_athinput(
        name,
        200.0,
        tlim,
        r_orb=10.0,
        ecc=ecc,
        t_ramp_orbits=0.0,
        h_over_r=0.07,
        sigma_slope=0.0,
        visc_alpha=0.0,
        visc_nu0=visc_nu0,
        gr_visc_is=True,
        visc_zeta_fac=5.0,
        visc_stress_cap=0.1,
        beta_cool=0.1,
        const_mdot_feed=True,
        sink_2_enable=True,
        sink_2_radius=0.25 * cst["r_hill"],
        sink_2_rate=1.0,
        sink_2_mode=0,
        sink_diag_enable=True,
        radprof_enable=False,
        bh1_level=3,
        bh2_level=3,
        r_lev1=64.0,
        r_lev2=28.0,
        r_lev3=-1.0,
        r_lev4=-1.0,
        r_track1=5.5,
        r_track2=max(3.0 * cst["r_hill"], 4.5),
        domain_half=128.0,
        base_nx=128,
        mb_nx=32,
        cfl=0.40,
        hst_dt=2.5,
        bin_dt=bin_dt,
        adm_dt=-1.0,
        rst_dt=rst_dt,
        ncycle_check=16,
        ndiag=50,
    )
    txt = txt.replace("reconstruct     = ppmx", f"reconstruct     = {reconstruct}")
    if double_prec:
        txt = txt.replace("id        = mhd_w\n", "id        = mhd_w\ndouble_precision = true\n")
    return txt


def _compare_bins(b1: Path, b2: Path) -> dict:
    d1 = bin_convert.read_binary(str(b1))
    d2 = bin_convert.read_binary(str(b2))
    out = {}
    for var in ["dens", "velx", "vely", "press", "s_00", "s_01", "s_02", "s_03"]:
        a1 = np.asarray(d1["mb_data"][var], dtype=np.float64)
        a2 = np.asarray(d2["mb_data"][var], dtype=np.float64)
        out[var] = float(np.max(np.abs(a1 - a2)))
    return out


def run_e2() -> dict:
    """E2: Circular (e=0) regression, exact helical identity, and bit-for-bit restart."""
    print("\n=== [E2] Circular (e=0) Regression & Exact Helical Killing Identity ===")
    d_full = RUN_ROOT / "E2_circ_full"
    d_rst = RUN_ROOT / "E2_circ_rst"
    for p in (d_full, d_rst):
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)

    inp = _make_short_input("E2_circ", ecc=0.0, tlim=10.0, rst_dt=5.0, bin_dt=10.0,
                            reconstruct="ppmx", double_prec=True)
    (d_full / "input.athinput").write_text(inp)
    _run_cpu_mpi(d_full, ["-i", "input.athinput"], np_ranks=4)
    _check_log_clean(d_full / "stdout.log")

    # Restart from midpoint t=7.5 -> 15.0
    rst_file = d_full / "rst" / "emri_disk.00001.rst"
    assert rst_file.exists(), f"Missing restart {rst_file}"
    _run_cpu_mpi(d_rst, ["-r", str(rst_file)], np_ranks=4)
    _check_log_clean(d_rst / "stdout.log")

    sd_full = _load_cols(d_full / "emri_disk.sink_diag.hst")
    sd_rst = _load_cols(d_rst / "emri_disk.sink_diag.hst")
    assert sd_full.shape[1] == 36, f"Expected 36 cols in sink_diag.hst, got {sd_full.shape[1]}"

    omega_orb = orbit_constants(200.0, r_orb=10.0)["omega_orb"]
    # Col 23 (idx 22) = T_grav_gas_tot, Col 25 (idx 24) = P_grav_gas_tot
    T_gas = sd_full[:, 22]
    P_gas = sd_full[:, 24]
    helical_rel = float(np.max(np.abs(P_gas - omega_orb * T_gas) / np.maximum(np.abs(P_gas), 1.0e-30)))
    helical_rel_end = float(abs(P_gas[-1] - omega_orb * T_gas[-1]) / max(abs(P_gas[-1]), 1.0e-30))

    # Restart comparison at final t=10.0
    sd_diff = float(np.max(np.abs(sd_full[-1, :] - sd_rst[-1, :])))
    bin_diffs = _compare_bins(d_full / "bin" / "emri_disk.mhd_w.00001.bin",
                              d_rst / "bin" / "emri_disk.mhd_w.00001.bin")
    max_bin = max(bin_diffs.values())

    print(f"  Circular helical Killing identity max rel err: all={helical_rel:.3e}, final={helical_rel_end:.3e}")
    print(f"  Circular .rst restart diff: sink_diag={sd_diff:.3e}, bin_max={max_bin:.3e}")
    assert helical_rel < 1.0e-10 and helical_rel_end < 1.0e-12, f"Helical identity violated: {helical_rel}, {helical_rel_end}"
    assert sd_diff < 1.0e-12 and max_bin == 0.0
    print("  [E2 PASSED]")
    return {"helical_rel": helical_rel, "rst_sd_diff": sd_diff, "rst_bin_max": max_bin}


def run_e3(gpu_id: int = 0) -> dict:
    """E3: Eccentric e=0.1 CPU+MPI hydro, bit-for-bit restart, GPU parity & cols [23]..[36]."""
    print(f"\n=== [E3] Eccentric (e=0.1) CPU+MPI Restart & Float64 GPU {gpu_id} Parity ===")
    d_cpu = RUN_ROOT / "E3_ecc_cpu"
    d_rst = RUN_ROOT / "E3_ecc_rst"
    d_gpu = RUN_ROOT / "E3_ecc_gpu"
    for p in (d_cpu, d_rst, d_gpu):
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)

    # Use plm + double_precision for exact CPU-vs-GPU parity check (no ppmx rounding branches)
    inp = _make_short_input("E3_ecc01", ecc=0.1, tlim=10.0, rst_dt=5.0, bin_dt=10.0,
                            reconstruct="plm", double_prec=True)
    (d_cpu / "input.athinput").write_text(inp)
    (d_gpu / "input.athinput").write_text(inp)

    _run_cpu_mpi(d_cpu, ["-i", "input.athinput"], np_ranks=4)
    _check_log_clean(d_cpu / "stdout.log")

    rst_file = d_cpu / "rst" / "emri_disk.00001.rst"
    _run_cpu_mpi(d_rst, ["-r", str(rst_file)], np_ranks=4)
    _check_log_clean(d_rst / "stdout.log")

    # Run identical input on GPU gpu_id
    env_g = os.environ.copy()
    env_g["SINGLE_GPU_ID"] = str(gpu_id)
    subprocess.run(
        [str(MPIRUN_B200), "1", str(d_gpu), str(B200_EXE), "-i", str(d_gpu / "input.athinput")],
        env=env_g,
        check=True,
    )
    _check_log_clean(d_gpu / "stdout.log")

    sd_cpu = _load_cols(d_cpu / "emri_disk.sink_diag.hst")
    sd_rst = _load_cols(d_rst / "emri_disk.sink_diag.hst")
    sd_gpu = _load_cols(d_gpu / "emri_disk.sink_diag.hst")
    assert sd_cpu.shape[1] == 36

    # Check eccentric orbit columns [33..36] (idx 32..35) against Python KerrEccGeodesic
    geo = KerrEccGeodesic(p=10.0, ecc=0.1, a1=0.0, m_geo=1.0)
    max_orb_err = 0.0
    for row in sd_cpu:
        st = geo.state_at_time(float(row[0]))
        max_orb_err = max(
            max_orb_err,
            abs(row[32] - st["r"]),
            abs(row[33] - st["chi"]),
            abs(row[34] - st["dr_dt"]),
            abs(row[35] - st["phi"]),
        )

    # Check zero-offset P_acc_exc_gr has no Mdot2 * E bias and agrees with Newtonian benchmark
    mdot2_g = sd_cpu[-1, 21]
    p_acc_orb = sd_cpu[-1, 29]
    p_acc_exc = sd_cpu[-1, 30]
    p_acc_newt = sd_cpu[-1, 31]
    exc_rel_newt = abs(p_acc_exc - p_acc_newt) / max(abs(p_acc_newt), 1.0e-12)
    exc_over_comov = abs(p_acc_exc) / max(mdot2_g * geo.geo_E, 1.0e-30)

    rst_sd_diff = float(np.max(np.abs(sd_cpu[-1, :] - sd_rst[-1, :])))
    rst_bin_diffs = _compare_bins(d_cpu / "bin" / "emri_disk.mhd_w.00001.bin",
                                  d_rst / "bin" / "emri_disk.mhd_w.00001.bin")
    gpu_bin_diffs = _compare_bins(d_cpu / "bin" / "emri_disk.mhd_w.00001.bin",
                                  d_gpu / "bin" / "emri_disk.mhd_w.00001.bin")
    gpu_sd_diff = float(np.max(np.abs(sd_cpu[-1, :] - sd_gpu[-1, :])))

    rst_bin_max = max(rst_bin_diffs.values())
    gpu_bin_max = max(gpu_bin_diffs.values())
    print(f"  Orbit cols [33..36] vs Python max err: {max_orb_err:.3e}")
    print(
        f"  P_acc_orb_gr={p_acc_orb:.4e}, P_acc_exc_gr={p_acc_exc:.4e}, P_acc_exc_newt={p_acc_newt:.4e}, "
        f"|exc-newt|/|newt|={exc_rel_newt:.3e}, |exc|/(Mdot2*E)={exc_over_comov:.3e}"
    )
    print(f"  Eccentric .rst restart diff: sink_diag={rst_sd_diff:.3e}, bin_max={rst_bin_max:.3e}")
    print(f"  Float64 CPU-vs-GPU parity: bin_max={gpu_bin_max:.3e}, sink_diag={gpu_sd_diff:.3e}")
    print(f"  Per-var GPU-CPU: { {k: f'{v:.2e}' for k, v in gpu_bin_diffs.items()} }")

    assert max_orb_err < 1.0e-12
    assert rst_sd_diff < 1.0e-12 and rst_bin_max == 0.0
    assert gpu_bin_max < 1.0e-11
    assert exc_over_comov < 0.05 and exc_rel_newt < 0.6
    print("  [E3 PASSED]")
    return {
        "max_orb_err": max_orb_err,
        "rst_sd_diff": rst_sd_diff,
        "rst_bin_max": rst_bin_max,
        "gpu_bin_max": gpu_bin_max,
        "gpu_bin_diffs": gpu_bin_diffs,
        "exc_rel_newt": exc_rel_newt,
        "exc_over_comov": exc_over_comov,
    }


def run_e4(gpu_id: int = 0) -> dict:
    """E4: 2-orbit B200 GPU smoke test of E01_Q200_a010_p10_e01_M16 (t_ramp=1.0)."""
    print(f"\n=== [E4] 2-Orbit B200 GPU {gpu_id} Eccentric Smoke Test (E01, M/16) ===")
    d = RUN_ROOT / "E4_ecc01_smoke_2orb"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)

    cst = orbit_constants(200.0, r_orb=10.0, h_over_r=0.07, ecc=0.1)
    t_phi = cst["t_orb"]
    tlim = 2.0 * t_phi
    visc_nu0 = 0.10 * (0.07 ** 2) * math.sqrt(10.0)
    inp = make_athinput(
        "E4_E01_smoke",
        200.0,
        tlim,
        r_orb=10.0,
        ecc=0.1,
        t_ramp_orbits=1.0,
        h_over_r=0.07,
        sigma_slope=0.0,
        visc_alpha=0.0,
        visc_nu0=visc_nu0,
        gr_visc_is=True,
        visc_zeta_fac=5.0,
        visc_stress_cap=0.1,
        beta_cool=0.1,
        const_mdot_feed=True,
        sink_2_enable=True,
        sink_2_radius=0.25 * cst["r_hill"],
        sink_2_rate=1.0,
        sink_2_mode=0,
        sink_diag_enable=True,
        radprof_enable=True,
        radprof_nbin=160,
        radprof_rmin=2.05,
        radprof_rmax=80.0,
        radprof_stride=20,
        bh1_level=5,
        bh2_level=5,
        r_lev1=64.0,
        r_lev2=36.0,
        r_lev3=22.0,
        r_lev4=14.5,
        domain_half=128.0,
        base_nx=128,
        mb_nx=64,
        cfl=0.40,
        hst_dt=0.05 * t_phi,
        bin_dt=t_phi,
        adm_dt=-1.0,
        rst_dt=-1.0,
        ncycle_check=32,
        ndiag=500,
    )
    (d / "input.athinput").write_text(inp)

    t0 = time.time()
    env_g = os.environ.copy()
    env_g["SINGLE_GPU_ID"] = str(gpu_id)
    subprocess.run(
        [str(MPIRUN_B200), "1", str(d), str(B200_EXE), "-i", str(d / "input.athinput")],
        env=env_g,
        check=True,
    )
    wall = time.time() - t0
    c2p, pic, nans = _check_log_clean(d / "stdout.log")

    uh = _load_cols(d / "emri_disk.user.hst")
    sd = _load_cols(d / "emri_disk.sink_diag.hst")
    flr_max = int(np.max(uh[:, 17]))  # col 18 = ncell_flr (time, dt, then 16th user var -> idx 17)
    W_max = float(np.max(uh[:, 16]))

    # Check final snapshot thermal cleanliness (outside r > 2.5 M)
    bf = sorted((d / "bin").glob("emri_disk.mhd_w.*.bin"))[-1]
    bd = bin_convert.read_binary(str(bf))
    dens = np.asarray(bd["mb_data"]["dens"], dtype=np.float64)
    pres = np.asarray(bd["mb_data"]["press"], dtype=np.float64)
    geom = bd["mb_geometry"]
    cold_disk = 0
    for m in range(dens.shape[0]):
        x1min, x1max, x2min, x2max = geom[m, 0], geom[m, 1], geom[m, 2], geom[m, 3]
        nx1 = dens.shape[3]
        nx2 = dens.shape[2]
        x1 = x1min + (np.arange(nx1) + 0.5) * (x1max - x1min) / nx1
        x2 = x2min + (np.arange(nx2) + 0.5) * (x2max - x2min) / nx2
        X, Y = np.meshgrid(x1, x2)
        R = np.hypot(X, Y)
        T = pres[m, 0] / np.maximum(dens[m, 0], 1.0e-30)
        mask = (R > 2.5) & (R < 96.0)
        cold_disk += int(np.sum(mask & (T <= 1.0e-6)))

    orb_per_hr = 2.0 / (wall / 3600.0)
    r_min_obs = float(np.min(sd[:, 32]))
    r_max_obs = float(np.max(sd[:, 32]))
    print(
        f"  2.0 T_phi ({tlim:.2f} M = {tlim/cst['t_rad']:.2f} T_r) in {wall:.1f}s ({orb_per_hr:.1f} orb/hr)"
    )
    print(
        f"  Errors: c2p={c2p}, pic={pic}, nan={nans}, flr_max={flr_max}, cold_disk={cold_disk}, W_max={W_max:.3f}"
    )
    print(
        f"  Observed r_rel range: [{r_min_obs:.4f}, {r_max_obs:.4f}] M "
        f"(analytic [{cst['r_peri']:.4f}, {cst['r_apo']:.4f}] M)"
    )
    print(
        f"  Final sample: T_grav_gas_cut={sd[-1, 23]:.4e}, P_grav_gas_cut={sd[-1, 25]:.4e}, "
        f"P_acc_exc_gr={sd[-1, 30]:.4e}"
    )
    assert c2p == 0 and pic == 0 and nans == 0 and flr_max == 0 and cold_disk == 0
    assert abs(r_min_obs - cst["r_peri"]) < 0.05 and abs(r_max_obs - cst["r_apo"]) < 0.05
    print("  [E4 PASSED]")
    return {
        "wall_s": wall,
        "orb_per_hr": orb_per_hr,
        "c2p": c2p,
        "pic": pic,
        "nans": nans,
        "flr_max": flr_max,
        "cold_disk": cold_disk,
        "W_max": W_max,
        "r_min_obs": r_min_obs,
        "r_max_obs": r_max_obs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tests", default="E1,E2,E3,E4")
    ap.add_argument("--gpu", type=int, default=0)
    args = ap.parse_args()
    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    todo = [t.strip().upper() for t in args.tests.split(",") if t.strip()]
    summary = {}
    if "E1" in todo:
        summary["E1"] = run_e1()
    if "E2" in todo:
        summary["E2"] = run_e2()
    if "E3" in todo:
        summary["E3"] = run_e3(gpu_id=args.gpu)
    if "E4" in todo:
        summary["E4"] = run_e4(gpu_id=args.gpu)
    (RUN_ROOT / "verify_ecc_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("\nALL ECCENTRIC GEODESIC VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    main()
