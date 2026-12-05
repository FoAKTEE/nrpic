//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file z4c_adm_mass.cpp
//! \brief NRPIC: surface integrals of the total (ADM) mass on coordinate spheres, written
//! to <basename>.adm_mass.txt during a run (tracks/core/interfaces/diagnostics.md).
//!
//! <z4c>
//!   adm_mass_nrad      = 0     number of spheres; 0 or absent: off, nothing is written
//!   adm_mass_radius_<k>        coordinate radius of sphere k = 0 .. nrad-1 (required)
//!   adm_mass_dt        = 0     a record at the end of every step that crosses a multiple
//!                              of this time; 0 or absent: every step.  A new run also
//!                              records its initial state.
//!   adm_mass_ntheta    = 24    Gauss-Legendre points in the polar angle; 2 ntheta
//!                              equidistant points in azimuth
//!   adm_mass_nstencil  = 2 ng  points per direction of the Lagrange interpolation
//!                              (even, 2 .. 2 ng with ng ghost cells)
//!   adm_mass_center_x1, _x2, _x3 = 0   centre of the spheres
//! Every key is read only if present, so the parameter dump of a deck without the option
//! does not change.
//!
//! Per sphere of radius r, with n^i the flat unit normal and Cartesian components,
//!   M_adm(r) = (1/16 pi) oint (d_j gamma_ij - d_i gamma_jj) n^i r^2 dOmega,
//!   M_psi(r) = -(1/2 pi) oint n^i d_i psi r^2 dOmega,   psi = det(gamma)^(1/12),
//!   m_out(r) = rest mass of the particles outside the sphere.
//! M_adm is the ADM surface integral at finite radius; it equals the total mass only as
//! r grows on a slice that is asymptotically flat there (in isotropic coordinates of a
//! mass M it is M (1 + M/2r)^3).  M_psi is the conformal-factor part of the same
//! integral, M_adm = M_psi + (1/16 pi) oint Gamma~^i n_i dS for a conformal metric of
//! unit determinant as r grows; on a conformally flat slice it is the total mass at
//! every radius outside the matter (psi is harmonic there).
//!
//! The metric gamma_ij = psi^4 g~_ij is taken from the evolved variables (chi, g~_ij),
//! whose ghost cells are filled at the start of a run and at the end of every step.  The
//! derivatives are those of the Lagrange interpolant of each variable at the point of the
//! sphere (order nstencil - 1), so no derivative is stored on the mesh and no ghost
//! exchange is needed.  Each point belongs to the one MeshBlock that contains it; the
//! sums are added over MPI ranks.  The particle column uses the positions of the start
//! of the step (the particles are pushed after the tasks of the last stage).
//!
//! A run continued with -r appends to the file of the earlier segments (records of
//! cycles the continued run writes again are removed first), and the rule of adm_mass_dt
//! has no memory, so the records are those of the uninterrupted run.

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

#if MPI_PARALLEL_ENABLED
#include <mpi.h>
#endif

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "particles/particles.hpp"
#include "z4c/z4c.hpp"

namespace {

//----------------------------------------------------------------------------------------
//! nodes x (cosines of the polar angle) and weights w of the Gauss-Legendre rule with n
//! points on [-1, 1], by Newton iteration on the Legendre polynomial

void AdmMassGaussLegendre(const int n, std::vector<Real> &x, std::vector<Real> &w) {
  x.assign(n, 0.0);
  w.assign(n, 0.0);
  for (int i=0; i<n; ++i) {
    Real z = std::cos(M_PI*(static_cast<Real>(i) + 0.75)/(static_cast<Real>(n) + 0.5));
    Real dp = 1.0;
    for (int it=0; it<100; ++it) {
      Real p0 = 1.0, p1 = z;
      for (int l=2; l<=n; ++l) {
        const Real p2 = ((2.0*l - 1.0)*z*p1 - (l - 1.0)*p0)/static_cast<Real>(l);
        p0 = p1;
        p1 = p2;
      }
      if (n == 1) { p0 = 1.0; p1 = z; }
      dp = static_cast<Real>(n)*(z*p1 - p0)/(z*z - 1.0);
      const Real dz = p1/dp;
      z -= dz;
      if (std::abs(dz) < 1.0e-15) break;
    }
    // derivative at the converged node
    Real p0 = 1.0, p1 = z;
    for (int l=2; l<=n; ++l) {
      const Real p2 = ((2.0*l - 1.0)*z*p1 - (l - 1.0)*p0)/static_cast<Real>(l);
      p0 = p1;
      p1 = p2;
    }
    dp = static_cast<Real>(n)*(z*p1 - p0)/(z*z - 1.0);
    x[i] = z;
    w[i] = 2.0/((1.0 - z*z)*dp*dp);
  }
}

//----------------------------------------------------------------------------------------
//! prepares the file of the earlier segments of a continued run for appending: records
//! of cycles at or after `cycle` are removed (a segment killed after its last restart
//! file has written them, and this run writes them again), as is a last line without its
//! end.  Returns false if there is no file with a header; the caller starts a new one.

bool AdmMassTrim(const std::string &fname, const int cycle) {
  std::ifstream fin(fname.c_str());
  if (!fin.is_open()) return false;
  std::string text((std::istreambuf_iterator<char>(fin)), std::istreambuf_iterator<char>());
  fin.close();
  std::string kept;
  bool header = false, dropped = false;
  std::size_t beg = 0;
  while (beg < text.size()) {
    const std::size_t end = text.find('\n', beg);
    if (end == std::string::npos) { dropped = true; break; }
    const std::string line = text.substr(beg, end - beg + 1);
    beg = end + 1;
    if (line[0] == '#') {
      header = true;
      kept += line;
      continue;
    }
    char *rest = nullptr;
    const long c = std::strtol(line.c_str(), &rest, 10);
    if (rest == line.c_str() || c >= static_cast<long>(cycle)) {
      dropped = true;
    } else {
      kept += line;
    }
  }
  if (!header) return false;
  if (dropped) {
    const std::string tmp = fname + ".tmp";
    std::ofstream fout(tmp.c_str(), std::ios::out | std::ios::trunc);
    fout << kept;
    fout.close();
    if (!fout || std::rename(tmp.c_str(), fname.c_str()) != 0) {
      std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                << std::endl << "Could not rewrite '" << fname
                << "' for a continued run" << std::endl;
      std::exit(EXIT_FAILURE);
    }
  }
  return true;
}

} // namespace

namespace z4c {

//----------------------------------------------------------------------------------------
//! \fn  void Z4c::AdmMassInit
//! \brief reads the options of the ADM mass on spheres (called by the constructor)

void Z4c::AdmMassInit(ParameterInput *pin) {
  adm_mass_nrad = 0;
  if (!pin->DoesParameterExist("z4c", "adm_mass_nrad")) return;
  const int nrad_in = pin->GetInteger("z4c", "adm_mass_nrad");
  if (nrad_in <= 0) return;
  Mesh *pm = pmy_pack->pmesh;
  auto fatal = [](const std::string &msg) {
    std::cout << "### FATAL ERROR in " << __FILE__ << std::endl
              << "<z4c> adm_mass: " << msg << std::endl;
    std::exit(EXIT_FAILURE);
  };
  if (!pm->three_d) { fatal("needs a three-dimensional mesh"); }
  const char *cname[3] = {"adm_mass_center_x1", "adm_mass_center_x2",
                          "adm_mass_center_x3"};
  for (int d=0; d<3; ++d) {
    adm_mass_center[d] = pin->DoesParameterExist("z4c", cname[d]) ?
                         pin->GetReal("z4c", cname[d]) : 0.0;
  }
  const Real lo[3] = {pm->mesh_size.x1min, pm->mesh_size.x2min, pm->mesh_size.x3min};
  const Real hi[3] = {pm->mesh_size.x1max, pm->mesh_size.x2max, pm->mesh_size.x3max};
  adm_mass_radius.clear();
  for (int k=0; k<nrad_in; ++k) {
    const std::string key = "adm_mass_radius_" + std::to_string(k);
    if (!pin->DoesParameterExist("z4c", key)) { fatal(key + " is not set"); }
    const Real r = pin->GetReal("z4c", key);
    if (!(r > 0.0)) { fatal(key + " must be positive"); }
    for (int d=0; d<3; ++d) {
      if (!(adm_mass_center[d] - r > lo[d] && adm_mass_center[d] + r < hi[d])) {
        fatal("the sphere of " + key + " does not lie inside the mesh");
      }
    }
    adm_mass_radius.push_back(r);
  }
  adm_mass_dt = pin->DoesParameterExist("z4c", "adm_mass_dt") ?
                pin->GetReal("z4c", "adm_mass_dt") : 0.0;
  adm_mass_ntheta = pin->DoesParameterExist("z4c", "adm_mass_ntheta") ?
                    pin->GetInteger("z4c", "adm_mass_ntheta") : 24;
  if (adm_mass_ntheta < 2) { fatal("adm_mass_ntheta must be at least 2"); }
  const int ng = pm->mb_indcs.ng;
  adm_mass_nstencil = pin->DoesParameterExist("z4c", "adm_mass_nstencil") ?
                      pin->GetInteger("z4c", "adm_mass_nstencil") : 2*ng;
  if (adm_mass_nstencil < 2 || adm_mass_nstencil > 2*ng || adm_mass_nstencil > 8 ||
      (adm_mass_nstencil % 2) != 0) {
    fatal("adm_mass_nstencil must be even, at least 2 and at most twice the number of "
          "ghost cells (and at most 8)");
  }
  adm_mass_nrad = nrad_in;
  adm_mass_fname = pin->GetString("job", "basename") + ".adm_mass.txt";
  // a run started with -r continues the file (main.cpp sets <job> restart_file)
  adm_mass_continued = pin->DoesParameterExist("job", "restart_file");
  adm_mass_file_ready = false;
}

//----------------------------------------------------------------------------------------
//! \fn  void Z4c::AdmMassStartup
//! \brief record of the initial state of a new run (Driver::Initialize, after the ghost
//! cells are set).  A continued run writes none: the uninterrupted run has none there.

void Z4c::AdmMassStartup(bool res_flag) {
  if (adm_mass_nrad == 0 || res_flag) return;
  AdmMassRecord(pmy_pack->pmesh->ncycle, pmy_pack->pmesh->time);
}

//----------------------------------------------------------------------------------------
//! \fn  void Z4c::AdmMassStep
//! \brief record at the end of a step (tasks of the last stage, before the driver adds
//! dt): every step, or every step that crosses a multiple of adm_mass_dt.  The rule uses
//! the two times of the step only, so a continued run records what the uninterrupted
//! run records.

void Z4c::AdmMassStep(Driver *pdrive, int stage) {
  if (adm_mass_nrad == 0 || stage != pdrive->nexp_stages) return;
  Mesh *pm = pmy_pack->pmesh;
  const Real t0 = pm->time;
  const Real t1 = pm->time + pm->dt;
  if (adm_mass_dt > 0.0) {
    if (std::floor(t1/adm_mass_dt + 1.0e-9) <= std::floor(t0/adm_mass_dt + 1.0e-9)) {
      return;
    }
  }
  AdmMassRecord(pm->ncycle + 1, t1);
}

//----------------------------------------------------------------------------------------
//! \fn  void Z4c::AdmMassRecord
//! \brief computes the integrals on every sphere and appends one line to the file

void Z4c::AdmMassRecord(int cycle, Real time) {
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int nmb = pmy_pack->nmb_thispack;
  const int nrad_l = adm_mass_nrad;
  const int nth = adm_mass_ntheta, nph = 2*adm_mass_ntheta;
  const int npr = nth*nph;
  const int npt = nrad_l*npr;
  const int ns = adm_mass_nstencil;
  const Real xc[3] = {adm_mass_center[0], adm_mass_center[1], adm_mass_center[2]};

  std::vector<Real> ct, wt;
  AdmMassGaussLegendre(nth, ct, wt);

  // points of the spheres and the MeshBlock of this rank that holds each (half-open
  // intervals, so that a point on a face between two blocks belongs to one of them)
  DvceArray2D<Real> pos("adm_mass_pos", npt, 3);
  DvceArray1D<int> blk("adm_mass_blk", npt);
  auto pos_h = Kokkos::create_mirror_view(pos);
  auto blk_h = Kokkos::create_mirror_view(blk);
  int nfound = 0;
  for (int g=0; g<nrad_l; ++g) {
    const Real r = adm_mass_radius[g];
    for (int it=0; it<nth; ++it) {
      const Real st = std::sqrt((1.0 - ct[it])*(1.0 + ct[it]));
      for (int ip=0; ip<nph; ++ip) {
        const int p = (g*nth + it)*nph + ip;
        const Real phi = 2.0*M_PI*(static_cast<Real>(ip) + 0.5)/static_cast<Real>(nph);
        const Real x = xc[0] + r*st*std::cos(phi);
        const Real y = xc[1] + r*st*std::sin(phi);
        const Real z = xc[2] + r*ct[it];
        pos_h(p,0) = x; pos_h(p,1) = y; pos_h(p,2) = z;
        blk_h(p) = -1;
        for (int m=0; m<nmb; ++m) {
          const auto &s = size.h_view(m);
          if (x >= s.x1min && x < s.x1max && y >= s.x2min && y < s.x2max &&
              z >= s.x3min && z < s.x3max) {
            blk_h(p) = m;
            ++nfound;
            break;
          }
        }
      }
    }
  }
  Kokkos::deep_copy(pos, pos_h);
  Kokkos::deep_copy(blk, blk_h);

  // integrands at the points: (d_j gamma_ij - d_i gamma_jj) n^i and n^i d_i psi
  DvceArray2D<Real> val("adm_mass_val", npt, 2);
  auto u0_ = u0;
  auto sz = size.d_view;
  const Real ppow = opt.chi_psi_power;
  const Real chi_floor = opt.chi_div_floor;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  par_for("adm_mass", DevExeSpace(), 0, npt-1,
  KOKKOS_LAMBDA(const int p) {
    const int m = blk(p);
    if (m < 0) {
      val(p,0) = 0.0;
      val(p,1) = 0.0;
      return;
    }
    const Real xp[3] = {pos(p,0), pos(p,1), pos(p,2)};
    const Real xmin[3] = {sz(m).x1min, sz(m).x2min, sz(m).x3min};
    const Real dx[3] = {sz(m).dx1, sz(m).dx2, sz(m).dx3};
    const int ist[3] = {is, js, ks};
    // Lagrange weights of the value and of the derivative on ns cell centres about the
    // point, per direction (nodes at 0 .. ns-1 in cells, the point at t)
    Real lw[3][8], dw[3][8];
    int i0[3];
    for (int d=0; d<3; ++d) {
      const Real xi = (xp[d] - xmin[d])/dx[d] - 0.5;
      const int ifirst = static_cast<int>(floor(xi)) - ns/2 + 1;
      const Real t = xi - static_cast<Real>(ifirst);
      i0[d] = ist[d] + ifirst;
      for (int a=0; a<ns; ++a) {
        Real l = 1.0, dl = 0.0;
        for (int b=0; b<ns; ++b) {
          if (b == a) continue;
          l *= (t - static_cast<Real>(b))/static_cast<Real>(a - b);
          Real pr = 1.0/static_cast<Real>(a - b);
          for (int c=0; c<ns; ++c) {
            if (c == a || c == b) continue;
            pr *= (t - static_cast<Real>(c))/static_cast<Real>(a - c);
          }
          dl += pr;
        }
        lw[d][a] = l;
        dw[d][a] = dl/dx[d];
      }
    }
    // chi and the conformal metric (xx, xy, xz, yy, yz, zz) with their gradients
    Real f[7], df[3][7];
    for (int v=0; v<7; ++v) {
      f[v] = 0.0;
      df[0][v] = 0.0; df[1][v] = 0.0; df[2][v] = 0.0;
    }
    for (int c=0; c<ns; ++c) {
      for (int b=0; b<ns; ++b) {
        const Real w23 = lw[2][c]*lw[1][b];
        const Real w2d3 = lw[2][c]*dw[1][b];
        const Real wd23 = dw[2][c]*lw[1][b];
        for (int a=0; a<ns; ++a) {
          const Real w0 = w23*lw[0][a];
          const Real wx = w23*dw[0][a];
          const Real wy = w2d3*lw[0][a];
          const Real wz = wd23*lw[0][a];
          for (int v=0; v<7; ++v) {
            const Real u = u0_(m, I_Z4C_CHI + v, i0[2]+c, i0[1]+b, i0[0]+a);
            f[v] += w0*u;
            df[0][v] += wx*u;
            df[1][v] += wy*u;
            df[2][v] += wz*u;
          }
        }
      }
    }
    const Real chi = (f[0] > chi_floor) ? f[0] : chi_floor;
    const Real psi = pow(chi, 1.0/ppow);
    const Real psi4 = (psi*psi)*(psi*psi);
    // gamma_ij = psi^4 g~_ij:  d_k gamma_ij = psi^4 (d_k g~_ij + 4 (d_k psi/psi) g~_ij)
    Real dlnpsi[3], dgam[3][6];
    for (int k=0; k<3; ++k) {
      dlnpsi[k] = df[k][0]/(ppow*chi);
      for (int v=0; v<6; ++v) {
        dgam[k][v] = psi4*(df[k][1+v] + 4.0*dlnpsi[k]*f[1+v]);
      }
    }
    // index of the symmetric pair (i,j): xx xy xz yy yz zz
    const int sym[3][3] = {{0, 1, 2}, {1, 3, 4}, {2, 4, 5}};
    const Real rr = sqrt(SQR(xp[0] - xc[0]) + SQR(xp[1] - xc[1]) + SQR(xp[2] - xc[2]));
    Real fn = 0.0, pn = 0.0;
    for (int i=0; i<3; ++i) {
      const Real ni = (xp[i] - xc[i])/rr;
      Real fi = 0.0;
      for (int j=0; j<3; ++j) {
        fi += dgam[j][sym[i][j]] - dgam[i][sym[j][j]];
      }
      fn += fi*ni;
      pn += psi*dlnpsi[i]*ni;
    }
    val(p,0) = fn;
    val(p,1) = pn;
  });
  auto val_h = Kokkos::create_mirror_view(val);
  Kokkos::deep_copy(val_h, val);

  // quadrature per sphere; rest mass of the particles outside each sphere
  std::vector<Real> sums(3*nrad_l + 1, 0.0);
  for (int g=0; g<nrad_l; ++g) {
    const Real r = adm_mass_radius[g];
    Real sa = 0.0, sp = 0.0;
    for (int it=0; it<nth; ++it) {
      Real ra = 0.0, rp = 0.0;
      for (int ip=0; ip<nph; ++ip) {
        const int p = (g*nth + it)*nph + ip;
        ra += val_h(p,0);
        rp += val_h(p,1);
      }
      const Real w = wt[it]*2.0*M_PI/static_cast<Real>(nph);
      sa += w*ra;
      sp += w*rp;
    }
    sums[3*g]   = r*r*sa/(16.0*M_PI);
    sums[3*g+1] = -r*r*sp/(2.0*M_PI);
  }
  particles::Particles *ppart = pmy_pack->ppart;
  if (ppart != nullptr && ppart->is_nrpic && ppart->nprtcl_thispack > 0) {
    auto pr = ppart->prtcl_rdata;
    const int np = ppart->nprtcl_thispack;
    for (int g=0; g<nrad_l; ++g) {
      const Real r2 = SQR(adm_mass_radius[g]);
      Real mo = 0.0;
      Kokkos::parallel_reduce("adm_mass_mout", Kokkos::RangePolicy<DevExeSpace>(0, np),
      KOKKOS_LAMBDA(const int p, Real &ls) {
        const Real mp = pr(IPM,p);
        if (mp > 0.0) {
          const Real d2 = SQR(pr(IPX,p) - xc[0]) + SQR(pr(IPY,p) - xc[1])
                        + SQR(pr(IPZ,p) - xc[2]);
          if (d2 > r2) { ls += mp; }
        }
      }, Kokkos::Sum<Real>(mo));
      sums[3*g+2] = mo;
    }
  }
  sums[3*nrad_l] = static_cast<Real>(nfound);
#if MPI_PARALLEL_ENABLED
  MPI_Allreduce(MPI_IN_PLACE, sums.data(), 3*nrad_l + 1, MPI_ATHENA_REAL, MPI_SUM,
                MPI_COMM_WORLD);
#endif
  if (global_variable::my_rank != 0) return;
  if (static_cast<int>(std::lround(sums[3*nrad_l])) != npt) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__ << std::endl
              << "<z4c> adm_mass: " << static_cast<int>(std::lround(sums[3*nrad_l]))
              << " of " << npt << " points of the spheres were found in a MeshBlock"
              << std::endl;
    std::exit(EXIT_FAILURE);
  }

  // the file: a new run starts it with its header; a continued run appends to the file
  // of the earlier segments when there is one
  if (!adm_mass_file_ready) {
    adm_mass_file_ready = true;
    const bool append = adm_mass_continued && AdmMassTrim(adm_mass_fname, cycle);
    if (!append) {
      FILE *fh = std::fopen(adm_mass_fname.c_str(), "w");
      if (fh == nullptr) {
        std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
                  << std::endl << "Could not open '" << adm_mass_fname << "'" << std::endl;
        std::exit(EXIT_FAILURE);
      }
      std::fprintf(fh, "# ADM mass on coordinate spheres (<z4c> adm_mass_nrad = %d): "
                   "centre %.16g %.16g %.16g, ntheta = %d, nphi = %d, stencil of %d "
                   "points per direction\n", nrad_l, xc[0], xc[1], xc[2], nth, nph, ns);
      std::fprintf(fh, "# M_adm = (1/16 pi) oint (d_j gamma_ij - d_i gamma_jj) n^i dS; "
                   "M_psi = -(1/2 pi) oint n^i d_i psi dS, psi = det(gamma)^(1/12); "
                   "m_out = rest mass of the particles outside the sphere (positions of "
                   "the start of the step)\n");
      std::fprintf(fh, "# 1:cycle 2:time");
      for (int g=0; g<nrad_l; ++g) {
        std::fprintf(fh, " %d:M_adm(r=%.10g) %d:M_psi(r=%.10g) %d:m_out(r=%.10g)",
                     3*g+3, adm_mass_radius[g], 3*g+4, adm_mass_radius[g],
                     3*g+5, adm_mass_radius[g]);
      }
      std::fprintf(fh, "\n");
      std::fclose(fh);
    }
  }
  FILE *fh = std::fopen(adm_mass_fname.c_str(), "a");
  if (fh == nullptr) {
    std::cout << "### FATAL ERROR in " << __FILE__ << " at line " << __LINE__
              << std::endl << "Could not open '" << adm_mass_fname << "'" << std::endl;
    std::exit(EXIT_FAILURE);
  }
  std::fprintf(fh, "%d %.16e", cycle, time);
  for (int g=0; g<nrad_l; ++g) {
    std::fprintf(fh, " %.16e %.16e %.16e", sums[3*g], sums[3*g+1], sums[3*g+2]);
  }
  std::fprintf(fh, "\n");
  std::fclose(fh);
}

} // namespace z4c
