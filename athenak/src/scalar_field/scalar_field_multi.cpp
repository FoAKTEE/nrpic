//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file scalar_field_multi.cpp
//! \brief Several minimally coupled scalar fields with their stochastic sources
//! (<scalar_field> nfields = 2..4; absent or 1: nothing of this file runs and the code is
//! that of the single field).  Uniform periodic cubic mesh, one MPI rank.
//!
//! Derivation in the variables of the code: tracks/core/JOURNAL-multi-field.md, entry 1;
//! interface: tracks/core/interfaces/multi_field.md; specification of Track E:
//! tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md (branch track/E-stoch-inf).
//!
//! Fields phi_I with Pi_I = n^mu d_mu phi_I (I = 1..n), flat field-space metric,
//!   V(phi_1..phi_n) = sum_I V_I(phi_I) + V_int        (scalar_field.hpp)
//!   d_t phi_I = beta^i d_i phi_I + alpha Pi_I
//!   d_t Pi_I  = beta^i d_i Pi_I + alpha (D^i D_i phi_I + K Pi_I - dV/dphi_I)
//!               + gamma^ij d_i alpha d_j phi_I
//!   E    = sum_I (Pi_I^2/2 + gamma^ij d_i phi_I d_j phi_I/2) + V
//!   S_i  = -sum_I Pi_I d_i phi_I
//!   S_ij = sum_I d_i phi_I d_j phi_I
//!          + gamma_ij (sum_I (Pi_I^2 - gamma^kl d_k phi_I d_l phi_I)/2 - V)
//!
//! Stochastic sources (noise = mukhanov_sasaki).  Background (proper time tau, a prime):
//!   phi_I' = Pi_I, Pi_I' = -3 H Pi_I - V_I, H^2 = (8 pi/3)(P2/2 + V), P2 = sum_I Pi_I^2,
//!   eps1 = 4 pi P2/H^2, eps2 = 6 + 2 sum_I V_I Pi_I/(H P2) - 2 eps1
//! (level 0: integrated in lockstep; level 1: the box means of the mesh).  Flat-gauge
//! perturbations Q_I = sum_alpha u_I^alpha a^alpha + c.c. with n independent complex unit
//! Gaussians a_n^alpha per wave vector (alpha = 1: degree of freedom 0, the draws of the
//! single field; alpha >= 2: degree of freedom 1 + alpha) and one n x n complex mode
//! matrix per shell |n|^2:
//!   u_I'' + 3 H u_I' + (k^2/a^2) u_I + sum_J M_IJ u_J = 0      (for every alpha),
//!   M_IJ = V_IJ + 8 pi [(3 - eps1) Pi_I Pi_J + (V_I Pi_J + Pi_I V_J)/H],
//! integrated with the stages of the fields (coordinate time, rate alpha_b).  Sources,
//! with the window W of the single field:
//!   S_I^alpha = u_I^alpha W'' + (2 u_I^alpha' + 3 H u_I^alpha) W',
//!   I_I(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_alpha S_I^alpha a_n^alpha e^(ik.(x - x0)) ],
//!   J = sum_I Pi_b,I I_I,   T^J_ij = J with the factor qh_i qh_j/qh^2,
//!   d_t Pi_I  += alpha_b I_I,
//!   d_t Khat  += -(4 pi alpha_b/H) J,
//!   d_t At_ij += (4 pi alpha_b/H) (delta_ij J/3 - T^J_ij).
//! For one field Q = (Pi_b/H) R and these are the sources of scalar_field_noise.cpp.
//! The tensor sources (scalar_field_noise_tensor.cpp) run beside them unchanged: they
//! need alpha_b, H, a, eps1, eps2 only.
//!
//! Start values of the mode matrices: text file noise_mode_file with the rows
//!   |n|^2  I  alpha  Re u  Im u  Re du/dtau  Im du/dtau        (I, alpha = 1..n)
//! for every shell (python/nrpic/sf_multi.py), multiplied by noise_mode_scale and by
//! noise_mode_scale_<alpha>.
//!
//! Initial slice (pgen scalar_field, id = stochastic): the hypersurface of the
//! longitudinal gauge as for the single field (scalar_field_slice.cpp), per mode with
//! A_I = W Q_I, B_I = (W Q_I)':
//!   Psi         = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I]
//!   delta phi_I = A_I - (Pi_I/H) Psi
//!   delta K     = 12 pi sum_I Pi_I delta phi_I
//!   delta Pi_I  = B_I - (Pi_I'/H + eps1 Pi_I) Psi - (4 pi Pi_I/H) sum_J Pi_J delta phi_J
//!   chi         = chi_b (1 - (p/2) Psi),  gt_ij = delta_ij,  At_ij = 0.
//! Psi is the potential of the comoving density perturbation; it equals -eps1 H a^2
//! R'/k^2 of the adiabatic curvature perturbation only on a straight trajectory.

#include <math.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <map>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "parameter_input.hpp"
#include "mesh/mesh.hpp"
#include "driver/driver.hpp"
#include "coordinates/adm.hpp"
#include "coordinates/cell_locations.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "scalar_field/scalar_field.hpp"

namespace scalarfield {

namespace {
void MultiFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in scalar_field_multi.cpp" << std::endl << msg
            << std::endl;
  std::exit(EXIT_FAILURE);
}

//! wave number times cell size of the centred first difference (the StencilWaveNumber
//! of scalar_field_noise.cpp)
Real MultiFirstSymbol(const Real kh, const int ng) {
  if (ng == 2) {
    return std::sin(kh);
  } else if (ng == 3) {
    return (4.0/3.0)*std::sin(kh) - (1.0/6.0)*std::sin(2.0*kh);
  }
  return 1.5*std::sin(kh) - 0.3*std::sin(2.0*kh) + (1.0/30.0)*std::sin(3.0*kh);
}

//! minus the symbol of the centred second difference times h^2 (the StencilSecondSymbol
//! of scalar_field_slice.cpp)
Real MultiSecondSymbol(const Real kh, const int ng) {
  if (ng == 2) {
    return 2.0 - 2.0*std::cos(kh);
  } else if (ng == 3) {
    return 5.0/2.0 - (8.0/3.0)*std::cos(kh) + (1.0/6.0)*std::cos(2.0*kh);
  }
  return 49.0/18.0 - 3.0*std::cos(kh) + 0.3*std::cos(2.0*kh)
         - (1.0/45.0)*std::cos(3.0*kh);
}

//! key of field number I (1-based): the bare name for field 1, name_<I> otherwise
std::string FieldKey(const std::string &name, const int field) {
  return (field == 1) ? name : name + "_" + std::to_string(field);
}

//! second derivative of the potential of one field (host): analytic for the closed
//! forms, the derivative of the cubic Hermite polynomial for a table, a fourth-order
//! centred difference of dV/dphi for the inflection form
template <typename TableType>
Real SfPotentialD2(const SfPotential &p, const TableType &tab, const Real phi) {
  if (p.kind == kPotQuadratic) {
    return p.m2;
  } else if (p.kind == kPotQuartic) {
    return p.m2 + 3.0*p.lambda*phi*phi;
  } else if (p.kind == kPotPlateau) {
    const Real e = std::exp(-phi/p.mu);
    return 2.0*p.v0*e*(2.0*e - 1.0)/(p.mu*p.mu);
  } else if (p.kind == kPotInflection) {
    const Real h = 1.0e-3*(std::fabs(phi) + std::fabs(p.vev));
    Real v, d[4];
    SfPotentialEval(p, tab, phi - 2.0*h, v, d[0]);
    SfPotentialEval(p, tab, phi - h, v, d[1]);
    SfPotentialEval(p, tab, phi + h, v, d[2]);
    SfPotentialEval(p, tab, phi + 2.0*h, v, d[3]);
    return (d[0] - 8.0*d[1] + 8.0*d[2] - d[3])/(12.0*h);
  }
  // table: in differences of the node values (scalar_field.hpp)
  return SfTableD2(p, tab, phi);
}

//! the matrix V_IJ at the point phi (host)
template <typename TableType>
void SfMultiPotentialD2(const SfMultiPotential &mp, const TableType &tab,
                        const Real phi[], Real d2[kSfMaxFields][kSfMaxFields]) {
  for (int f=0; f<mp.n; ++f) {
    for (int g=0; g<mp.n; ++g) { d2[f][g] = 0.0; }
    const SfTableRows<TableType> rows{tab, 2*f};
    d2[f][f] = SfPotentialD2(mp.p[f], rows, phi[f]);
  }
  if (mp.vint == kVintBilinear) {
    for (int f=0; f<mp.n; ++f) {
      for (int g=f+1; g<mp.n; ++g) {
        d2[f][g] += mp.g[f][g];
        d2[g][f] += mp.g[f][g];
      }
    }
  } else if (mp.vint == kVintBiquadratic) {
    for (int f=0; f<mp.n; ++f) {
      for (int g=f+1; g<mp.n; ++g) {
        d2[f][f] += mp.g[f][g]*phi[g]*phi[g];
        d2[g][g] += mp.g[f][g]*phi[f]*phi[f];
        d2[f][g] += 2.0*mp.g[f][g]*phi[f]*phi[g];
        d2[g][f] += 2.0*mp.g[f][g]*phi[f]*phi[g];
      }
    }
  }
}

//! lines "phi V dV/dphi" of a potential table, equally spaced in phi
void ReadPotentialTable(const std::string &fname, std::vector<double> &tp,
                        std::vector<double> &tv, std::vector<double> &td) {
  std::FILE *fp = std::fopen(fname.c_str(), "r");
  if (fp == nullptr) { MultiFatal("cannot open the potential table " + fname); }
  char line[512];
  while (std::fgets(line, sizeof(line), fp) != nullptr) {
    double a, b, c;
    if (line[0] == '#') continue;
    if (std::sscanf(line, "%lf %lf %lf", &a, &b, &c) == 3) {
      tp.push_back(a); tv.push_back(b); td.push_back(c);
    }
  }
  std::fclose(fp);
  const int nt = static_cast<int>(tp.size());
  if (nt < 2) { MultiFatal("the potential table " + fname + " has fewer than 2 rows"); }
  const double dp = (tp[nt-1] - tp[0])/static_cast<double>(nt - 1);
  for (int n=0; n<nt; ++n) {
    if (std::fabs(tp[n] - (tp[0] + n*dp)) > 1.0e-9*std::fabs(dp)) {
      MultiFatal("the potential table " + fname + " is not equally spaced in phi");
    }
  }
}
} // namespace

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiInit
//! \brief number of fields and the potentials of fields 2..n (constructor, after the
//! potential of field 1 has been read).  No parameter is read when nfields is absent.

void ScalarField::MultiInit(ParameterInput *pin) {
  nfields = 1;
  if (!pin->DoesParameterExist("scalar_field", "nfields")) return;
  const int n = pin->GetInteger("scalar_field", "nfields");
  if (n == 1) return;
  if (n < 1 || n > kSfMaxFields) {
    MultiFatal("<scalar_field> nfields must lie between 1 and "
               + std::to_string(kSfMaxFields));
  }
  Mesh *pm = pmy_pack->pmesh;
  if (pm->multilevel) {
    MultiFatal("<scalar_field> nfields > 1 needs a uniform mesh (several fields on a "
               "refined mesh are not implemented)");
  }
  if (!(pm->strictly_periodic)) {
    MultiFatal("<scalar_field> nfields > 1 needs periodic boundaries in all directions");
  }
  if (MeshModeRequested(pin)) {
    MultiFatal("<scalar_field> nfields > 1: noise_mode_eq = mesh and noise_level = 2 "
               "(local coefficients) are implemented for one field only");
  }
  if (pin->DoesParameterExist("scalar_field", "noise_background_eq")) {
    if (pin->GetString("scalar_field", "noise_background_eq").compare("constraint") != 0) {
      MultiFatal("<scalar_field> nfields > 1: noise_background_eq = evolved is "
                 "implemented for one field only");
    }
  }
  nfields = n;
  nvar_sf = 2*n;

  // ---- potentials: field 1 as read by the constructor, fields 2..n from the keys with
  // the suffix _<I>
  mpot.n = n;
  mpot.p[0] = pot;
  std::vector<std::vector<double>> tv(n), td(n);
  if (pot.kind == kPotTable) {
    for (int k=0; k<pot.ntab; ++k) {
      tv[0].push_back(pot_tab.h_view(0,k));
      td[0].push_back(pot_tab.h_view(1,k));
    }
  }
  for (int f=1; f<n; ++f) {
    SfPotential &q = mpot.p[f];
    const std::string name = pin->GetOrAddString("scalar_field",
                                                 FieldKey("potential", f + 1), "quadratic");
    const Real mass = pin->GetOrAddReal("scalar_field", FieldKey("mass", f + 1), 0.0);
    q.m2 = mass*mass;
    q.lambda = pin->GetOrAddReal("scalar_field", FieldKey("lambda", f + 1), 0.0);
    q.v0 = pin->GetOrAddReal("scalar_field", FieldKey("v0", f + 1), 0.0);
    q.mu = pin->GetOrAddReal("scalar_field", FieldKey("mu", f + 1), 1.0);
    q.vev = pin->GetOrAddReal("scalar_field", FieldKey("vev", f + 1), 1.0);
    q.offset = pin->GetOrAddReal("scalar_field", FieldKey("v_offset", f + 1), 0.0);
    if (name.compare("quadratic") == 0) {
      q.kind = kPotQuadratic;
    } else if (name.compare("quartic") == 0) {
      q.kind = kPotQuartic;
    } else if (name.compare("plateau") == 0) {
      q.kind = kPotPlateau;
    } else if (name.compare("inflection") == 0) {
      q.kind = kPotInflection;
    } else if (name.compare("table") == 0) {
      q.kind = kPotTable;
      std::vector<double> tp;
      ReadPotentialTable(pin->GetString("scalar_field", FieldKey("table_file", f + 1)),
                         tp, tv[f], td[f]);
      q.ntab = static_cast<int>(tp.size());
      q.tab_min = tp[0];
      q.tab_dphi = (tp[q.ntab-1] - tp[0])/static_cast<double>(q.ntab - 1);
    } else {
      MultiFatal("<scalar_field> " + FieldKey("potential", f + 1) + " = '" + name
                 + "' not recognized (quadratic, quartic, plateau, inflection, table)");
    }
  }
  int ntmax = 1;
  for (int f=0; f<n; ++f) { ntmax = std::max(ntmax, static_cast<int>(tv[f].size())); }
  Kokkos::realloc(mpot_tab, 2*n, ntmax);
  for (int f=0; f<n; ++f) {
    for (int k=0; k<ntmax; ++k) {
      const bool in = (k < static_cast<int>(tv[f].size()));
      mpot_tab.h_view(2*f,k) = in ? tv[f][k] : 0.0;
      mpot_tab.h_view(2*f+1,k) = in ? td[f][k] : 0.0;
    }
  }
  mpot_tab.template modify<HostMemSpace>();
  mpot_tab.template sync<DevExeSpace>();

  // ---- interaction
  {
    const std::string name = pin->GetOrAddString("scalar_field", "v_int", "none");
    if (name.compare("none") == 0) {
      mpot.vint = kVintNone;
    } else if (name.compare("bilinear") == 0) {
      mpot.vint = kVintBilinear;
    } else if (name.compare("biquadratic") == 0) {
      mpot.vint = kVintBiquadratic;
    } else {
      MultiFatal("<scalar_field> v_int = '" + name + "' not recognized (none, bilinear, "
                 "biquadratic)");
    }
    if (mpot.vint != kVintNone) {
      for (int f=0; f<n; ++f) {
        for (int g=f+1; g<n; ++g) {
          const std::string key = "v_int_g" + std::to_string(f + 1) + std::to_string(g + 1);
          const Real c = pin->GetOrAddReal("scalar_field", key, 0.0);
          mpot.g[f][g] = c;
          mpot.g[g][f] = c;
        }
      }
    }
  }
  if (global_variable::my_rank == 0) {
    std::cout << "ScalarField: " << n << " fields" << std::endl;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiNoiseOptions
//! \brief options of the stochastic sources of several fields (NoiseInit)

void ScalarField::MultiNoiseOptions(ParameterInput *pin) {
  if (nopt.level > 1) {
    MultiFatal("<scalar_field> nfields > 1: noise_level must be 0 or 1");
  }
  nfld = nfields + (nopt.kick_a ? 6 : 1);
  for (int al=0; al<nfields; ++al) {
    const std::string key = "noise_mode_scale_" + std::to_string(al + 1);
    mscale[al] = pin->GetOrAddReal("scalar_field", key, 1.0);
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiNoiseTables
//! \brief real factor of every field of u_noise for every mode (1 for I_1..I_n and J, the
//! projector components for T^J_ij), degrees of freedom and the shell factors (end of
//! NoiseInit: the arrays of the single field exist with the extents of this layout)

void ScalarField::MultiNoiseTables() {
  Mesh *pm = pmy_pack->pmesh;
  const int n = nfields;
  const int ng1 = pm->mesh_indcs.nx1;
  const int ng = pm->mb_indcs.ng;
  auto hp = Kokkos::create_mirror_view(proj);
  for (int q=0; q<nmode; ++q) {
    for (int f=0; f<=n; ++f) { hp(f,q) = 1.0; }
    if (nfld == n + 6) {
      Real qh[3];
      for (int d=0; d<3; ++d) {
        const Real kh = 2.0*M_PI*static_cast<Real>(mode_n[3*q+d])/static_cast<Real>(ng1);
        qh[d] = (nopt.projector == 0) ? MultiFirstSymbol(kh, ng) : kh;
      }
      const Real q2 = qh[0]*qh[0] + qh[1]*qh[1] + qh[2]*qh[2];
      hp(n+1,q) = qh[0]*qh[0]/q2;
      hp(n+2,q) = qh[0]*qh[1]/q2;
      hp(n+3,q) = qh[0]*qh[2]/q2;
      hp(n+4,q) = qh[1]*qh[1]/q2;
      hp(n+5,q) = qh[1]*qh[2]/q2;
    }
  }
  Kokkos::deep_copy(proj, hp);
  Kokkos::realloc(msh_re, nfld, n, nshell);
  Kokkos::realloc(msh_im, nfld, n, nshell);
  msyn_nf = nfld;
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiMeans
//! \brief box means (coordinate-volume weights) of every field and momentum and the rms
//! of their deviations from the means

void ScalarField::MultiMeans(Real mphi[], Real mpi[], Real rphi[], Real rpi[]) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmkji = (pmy_pack->nmb_thispack)*nx3*nx2*nx1;
  const int nkji = nx3*nx2*nx1;
  const int nji = nx2*nx1;
  const int n = nfields;
  auto u0_ = u0;
  Real mean[2*kSfMaxFields + 1];
  for (int pass=0; pass<2; ++pass) {
    Real mp[kSfMaxFields], mq[kSfMaxFields];
    for (int f=0; f<kSfMaxFields; ++f) {
      mp[f] = (pass == 1 && f < n) ? mean[2*f] : 0.0;
      mq[f] = (pass == 1 && f < n) ? mean[2*f+1] : 0.0;
    }
    const Real p0 = mp[0], p1 = mp[1], p2 = mp[2], p3 = mp[3];
    const Real q0 = mq[0], q1 = mq[1], q2 = mq[2], q3 = mq[3];
    const bool second = (pass == 1);
    array_sum::GlobalSum sum;
    Kokkos::parallel_reduce("sf_multi_means",
                            Kokkos::RangePolicy<>(DevExeSpace(), 0, nmkji),
    KOKKOS_LAMBDA(const int &idx, array_sum::GlobalSum &lsum) {
      int m = (idx)/nkji;
      int k = (idx - m*nkji)/nji;
      int j = (idx - m*nkji - k*nji)/nx1;
      int i = (idx - m*nkji - k*nji - j*nx1) + is;
      k += ks;
      j += js;
      const Real vol = size.d_view(m).dx1*size.d_view(m).dx2*size.d_view(m).dx3;
      const Real pm[kSfMaxFields] = {p0, p1, p2, p3};
      const Real qm[kSfMaxFields] = {q0, q1, q2, q3};
      array_sum::GlobalSum v;
      for (int c=0; c<NREDUCTION_VARIABLES; ++c) { v.the_array[c] = 0.0; }
      for (int f=0; f<n; ++f) {
        const Real a = u0_(m,2*f,k,j,i) - pm[f], b = u0_(m,2*f+1,k,j,i) - qm[f];
        v.the_array[2*f] = second ? vol*a*a : vol*a;
        v.the_array[2*f+1] = second ? vol*b*b : vol*b;
      }
      v.the_array[2*kSfMaxFields] = vol;
      lsum += v;
    }, Kokkos::Sum<array_sum::GlobalSum>(sum));
    const Real vol = sum.the_array[2*kSfMaxFields];
    for (int f=0; f<n; ++f) {
      if (pass == 0) {
        mean[2*f] = sum.the_array[2*f]/vol;
        mean[2*f+1] = sum.the_array[2*f+1]/vol;
        mphi[f] = mean[2*f];
        mpi[f] = mean[2*f+1];
      } else {
        rphi[f] = std::sqrt(sum.the_array[2*f]/vol);
        rpi[f] = std::sqrt(sum.the_array[2*f+1]/vol);
      }
    }
    if (rphi == nullptr) break;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiNoiseStart
//! \brief start of a new run (NoiseSetup): backgrounds of fields 2..n from the box means
//! and the mode matrices from the mode file

void ScalarField::MultiNoiseStart() {
  const int n = nfields;
  Real mphi[kSfMaxFields], mpi[kSfMaxFields];
  MultiMeans(mphi, mpi, nullptr, nullptr);
  for (int f=1; f<n; ++f) {
    y0[2+2*f] = mphi[f];
    y0[3+2*f] = mpi[f];
  }
  std::FILE *fp = std::fopen(nopt.mode_file.c_str(), "r");
  if (fp == nullptr) { MultiFatal("cannot open the mode file " + nopt.mode_file); }
  std::map<int,int> shell_of;
  for (int s=0; s<nshell; ++s) { shell_of[shell_n2[s]] = s; }
  std::vector<int> found(static_cast<std::size_t>(nshell)*n*n, 0);
  char line[1024];
  while (std::fgets(line, sizeof(line), fp) != nullptr) {
    if (line[0] == '#') continue;
    long n2, fi, al;
    double a, b, c, d;
    if (std::sscanf(line, "%ld %ld %ld %lf %lf %lf %lf", &n2, &fi, &al, &a, &b, &c, &d)
        != 7) continue;
    auto it = shell_of.find(static_cast<int>(n2));
    if (it == shell_of.end()) continue;
    if (fi < 1 || fi > n || al < 1 || al > n) continue;
    const int s = it->second;
    const int e = static_cast<int>((fi - 1)*n + (al - 1));
    const int i0 = iq0 + 4*(n*n*s + e);
    const Real sc = mode_scale*mscale[al-1];
    y0[i0] = sc*a; y0[i0+1] = sc*b; y0[i0+2] = sc*c; y0[i0+3] = sc*d;
    found[static_cast<std::size_t>(n)*n*s + e] = 1;
  }
  std::fclose(fp);
  for (int s=0; s<nshell; ++s) {
    for (int e=0; e<n*n; ++e) {
      if (!found[static_cast<std::size_t>(n)*n*s + e]) {
        MultiFatal("the mode file " + nopt.mode_file + " has no row for |n|^2 = "
                   + std::to_string(shell_n2[s]) + ", field " + std::to_string(e/n + 1)
                   + ", quantum mode " + std::to_string(e%n + 1)
                   + " (rows: n2 I alpha Re_u Im_u Re_du Im_du)");
      }
    }
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiBackground
//! \brief background at the state y of the lockstep data: bg = (alpha_b, phi_b1, Pi_b1,
//! H, a, eps1, eps2, V_1) as NoiseBackground, and phi_b, Pi_b, V_I of every field

void ScalarField::MultiBackground(const std::vector<Real> &y, Real bg[8], Real phib[],
                                  Real pib[], Real dvb[]) {
  const int n = nfields;
  Real mean[8];
  MeshMeans(mean);
  const Real p = pmy_pack->pz4c->opt.chi_psi_power;
  Real hub, a, v;
  if (nopt.bg_level == 0) {
    phib[0] = y[1];
    pib[0] = y[2];
    for (int f=1; f<n; ++f) {
      phib[f] = y[2+2*f];
      pib[f] = y[3+2*f];
    }
    a = std::exp(y[3]);
    SfMultiPotentialEval(mpot, mpot_tab.h_view, phib, v, dvb);
    Real p2 = 0.0;
    for (int f=0; f<n; ++f) { p2 += pib[f]*pib[f]; }
    hub = std::sqrt((8.0*M_PI/3.0)*(0.5*p2 + v));
  } else {
    MultiMeans(phib, pib, nullptr, nullptr);
    hub = -mean[2]/3.0;
    a = std::pow(mean[3], 2.0/p);
    SfMultiPotentialEval(mpot, mpot_tab.h_view, phib, v, dvb);
  }
  Real p2 = 0.0, vp = 0.0;
  for (int f=0; f<n; ++f) {
    p2 += pib[f]*pib[f];
    vp += dvb[f]*pib[f];
  }
  const Real eps1 = 4.0*M_PI*p2/(hub*hub);
  const Real eps2 = (p2 != 0.0) ? 6.0 + 2.0*vp/(hub*p2) - 2.0*eps1 : 0.0;
  bg[0] = mean[4];
  bg[1] = phib[0]; bg[2] = pib[0]; bg[3] = hub; bg[4] = a;
  bg[5] = eps1; bg[6] = eps2; bg[7] = dvb[0];
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiModeRHS
//! \brief time derivative of the lockstep data at the state y (after f[0] = 1), the shell
//! factors of the n + 6 fields and the coefficients of the kicks

void ScalarField::MultiModeRHS(const std::vector<Real> &y, std::vector<Real> &f) {
  const int n = nfields;
  Real bg[8], phib[kSfMaxFields], pib[kSfMaxFields], dvb[kSfMaxFields];
  MultiBackground(y, bg, phib, pib, dvb);
  const Real alp = bg[0], hub = bg[3], a = bg[4], eps1 = bg[5], eps2 = bg[6];

  // Friedmann background of the lockstep data (integrated also with level 1, as a
  // record): H from the constraint at the state y
  {
    Real ph[kSfMaxFields], pi[kSfMaxFields], dv[kSfMaxFields], v;
    ph[0] = y[1];
    pi[0] = y[2];
    for (int g=1; g<n; ++g) {
      ph[g] = y[2+2*g];
      pi[g] = y[3+2*g];
    }
    SfMultiPotentialEval(mpot, mpot_tab.h_view, ph, v, dv);
    Real p2 = 0.0;
    for (int g=0; g<n; ++g) { p2 += pi[g]*pi[g]; }
    const Real hb = std::sqrt((8.0*M_PI/3.0)*(0.5*p2 + v));
    f[1] = alp*pi[0];
    f[2] = alp*(-3.0*hb*pi[0] - dv[0]);
    f[3] = alp*hb;
    for (int g=1; g<n; ++g) {
      f[2+2*g] = alp*pi[g];
      f[3+2*g] = alp*(-3.0*hb*pi[g] - dv[g]);
    }
  }

  // mass matrix of the flat-gauge perturbations
  Real mm[kSfMaxFields][kSfMaxFields];
  SfMultiPotentialD2(mpot, mpot_tab.h_view, phib, mm);
  for (int i=0; i<n; ++i) {
    for (int j=0; j<n; ++j) {
      mm[i][j] += 8.0*M_PI*((3.0 - eps1)*pib[i]*pib[j]
                            + (dvb[i]*pib[j] + pib[i]*dvb[j])/hub);
    }
  }

  Mesh *pm = pmy_pack->pmesh;
  const Real len = pm->mesh_size.x1max - pm->mesh_size.x1min;
  const Real kf = 2.0*M_PI/len;
  const Real norm = 1.0/(len*std::sqrt(len));
  const Real s = nopt.sharpness;
  const Real dlnks = hub*(1.0 - eps1);
  const Real d2lnks = hub*hub*eps1*(eps2 - 1.0 + eps1);
  const Real fric = 3.0*hub;
  auto hr = Kokkos::create_mirror_view(msh_re);
  auto hi = Kokkos::create_mirror_view(msh_im);
  for (int sh=0; sh<nshell; ++sh) {
    const Real k = kf*std::sqrt(static_cast<Real>(shell_n2[sh]));
    const Real k2a2 = k*k/(a*a);
    // window and its first two proper-time derivatives (as NoiseModeRHS)
    const Real x = s*std::log(nopt.sigma*a*hub/k);
    const Real ch = std::cosh(x);
    const Real sech2 = 1.0/(ch*ch);
    const Real w1 = 0.5*s*sech2*dlnks;
    const Real w2 = 0.5*sech2*(s*d2lnks - 2.0*s*s*std::tanh(x)*dlnks*dlnks);
    const int base = iq0 + 4*n*n*sh;
    for (int al=0; al<n; ++al) {
      Real jr = 0.0, ji = 0.0;
      for (int i=0; i<n; ++i) {
        const int iu = base + 4*(i*n + al);
        const Real ur = y[iu], ui = y[iu+1], dr = y[iu+2], di = y[iu+3];
        Real mr = 0.0, mi = 0.0;
        for (int j=0; j<n; ++j) {
          const int ju = base + 4*(j*n + al);
          mr += mm[i][j]*y[ju];
          mi += mm[i][j]*y[ju+1];
        }
        f[iu] = alp*dr;
        f[iu+1] = alp*di;
        f[iu+2] = alp*(-fric*dr - k2a2*ur - mr);
        f[iu+3] = alp*(-fric*di - k2a2*ui - mi);
        const Real sr = norm*(ur*w2 + (2.0*dr + fric*ur)*w1);
        const Real si = norm*(ui*w2 + (2.0*di + fric*ui)*w1);
        hr(i,al,sh) = sr;
        hi(i,al,sh) = si;
        jr += pib[i]*sr;
        ji += pib[i]*si;
      }
      for (int fl=n; fl<nfld; ++fl) {
        hr(fl,al,sh) = jr;
        hi(fl,al,sh) = ji;
      }
    }
  }
  Kokkos::deep_copy(msh_re, hr);
  Kokkos::deep_copy(msh_im, hi);
  kick_pi_fac = nopt.pi_sign*alp;
  kick_k_fac = -4.0*M_PI*alp/hub;
  kick_a_fac = 4.0*M_PI*alp/hub;
  stage_eps1 = eps1; stage_eps2 = eps2; stage_hub = hub; stage_a = a;
  if (topt.on) { NoiseTensorModeRHS(y, f, bg); }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiSynthesize
//! \brief the first msyn_nf fields of u_noise on the active cells: the three
//! one-dimensional sums of NoiseSynthesize (same tables, same order) with the coefficient
//!   c_n = proj(f,n) sum_alpha msh(f,alpha,shell) a_n^alpha

void ScalarField::MultiSynthesize() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int nf = msyn_nf, np = npair, nxv = nxval, nmx = nmax, na = nfields;
  auto pstart = pair_start, pny = pair_ny, xstart = xval_start, xnx = xval_nx;
  auto mnz = mode_nz, mshell = mode_shell;
  auto are = alpha_re, aim = alpha_im, prj = proj;
  auto shr = msh_re, shi = msh_im;
  // noise_draws = independent (scalar_field_draws.cpp): Re of the mode matrix with the
  // draws A^alpha, Im with the second draws B^alpha
  const bool two = (draws_kind != kDrawsPair);
  auto bre = alpha2_re, bim = alpha2_im;
  auto tc = trig_c, ts = trig_s;
  auto g1r = g1_re, g1i = g1_im;
  auto g2r = g2_re, g2i = g2_im;
  auto noise = u_noise;

  for (int mb=0; mb<nmb; ++mb) {
    const int m = mb;
    // sum over n_z for every pair (n_x, n_y)
    par_for("sf_msyn_z", DevExeSpace(), 0, nf-1, 0, np-1, 0, nx3-1,
    KOKKOS_LAMBDA(const int f, const int p, const int k) {
      Real re = 0.0, im = 0.0;
      for (int q=pstart(p); q<pstart(p+1); ++q) {
        const int s = mshell(q);
        Real cr = 0.0, ci = 0.0;
        if (two) {
          for (int al=0; al<na; ++al) {
            cr += shr(f,al,s)*are(al,q) - shi(f,al,s)*bim(al,q);
            ci += shr(f,al,s)*aim(al,q) + shi(f,al,s)*bre(al,q);
          }
        } else {
        for (int al=0; al<na; ++al) {
          const Real ar = are(al,q), ai = aim(al,q);
          cr += shr(f,al,s)*ar - shi(f,al,s)*ai;
          ci += shr(f,al,s)*ai + shi(f,al,s)*ar;
        }
        }
        cr *= prj(f,q);
        ci *= prj(f,q);
        const Real c = tc(m,2,mnz(q)+nmx,k), sn = ts(m,2,mnz(q)+nmx,k);
        re += cr*c - ci*sn;
        im += cr*sn + ci*c;
      }
      g1r(f,p,k) = re;
      g1i(f,p,k) = im;
    });
    // sum over n_y for every n_x
    par_for("sf_msyn_y", DevExeSpace(), 0, nf-1, 0, nxv-1, 0, nx3-1, 0, nx2-1,
    KOKKOS_LAMBDA(const int f, const int x, const int k, const int j) {
      Real re = 0.0, im = 0.0;
      for (int p=xstart(x); p<xstart(x+1); ++p) {
        const Real c = tc(m,1,pny(p)+nmx,j), sn = ts(m,1,pny(p)+nmx,j);
        re += g1r(f,p,k)*c - g1i(f,p,k)*sn;
        im += g1r(f,p,k)*sn + g1i(f,p,k)*c;
      }
      g2r(f,x,k,j) = re;
      g2i(f,x,k,j) = im;
    });
    // sum over n_x; the partner modes -n double the real part
    par_for("sf_msyn_x", DevExeSpace(), 0, nf-1, 0, nx3-1, 0, nx2-1, 0, nx1-1,
    KOKKOS_LAMBDA(const int f, const int k, const int j, const int i) {
      Real re = 0.0;
      for (int x=0; x<nxv; ++x) {
        re += g2r(f,x,k,j)*tc(m,0,xnx(x)+nmx,i) - g2i(f,x,k,j)*ts(m,0,xnx(x)+nmx,i);
      }
      noise(m,f,k+ks,j+js,i+is) = 2.0*re;
    });
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiKick
//! \brief sources of Khat and At_ij of several fields, added to the right-hand side of
//! the spacetime variables after Z4c::CalcRHS (called from Kick; T^J_zz = J - T^J_xx -
//! T^J_yy)

void ScalarField::MultiKick() {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  const int is = indcs.is, ie = indcs.ie;
  const int js = indcs.js, je = indcs.je;
  const int ks = indcs.ks, ke = indcs.ke;
  const int nmb1 = pmy_pack->nmb_thispack - 1;
  auto zrhs = pmy_pack->pz4c->u_rhs;
  auto noise = u_noise;
  const int ikh = z4c::Z4c::I_Z4C_KHAT, iaxx = z4c::Z4c::I_Z4C_AXX;
  const bool do_k = nopt.kick_k, do_a = nopt.kick_a;
  const Real fk = kick_k_fac, fa = kick_a_fac;
  const int ij = nfields;
  par_for("sf_mkick", DevExeSpace(), 0, nmb1, ks, ke, js, je, is, ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real ir = noise(m,ij,k,j,i);
    if (do_k) { zrhs(m,ikh,k,j,i) += fk*ir; }
    if (do_a) {
      const Real txx = noise(m,ij+1,k,j,i), txy = noise(m,ij+2,k,j,i);
      const Real txz = noise(m,ij+3,k,j,i), tyy = noise(m,ij+4,k,j,i);
      const Real tyz = noise(m,ij+5,k,j,i);
      const Real tzz = ir - txx - tyy;
      const Real third = ir/3.0;
      zrhs(m,iaxx  ,k,j,i) += fa*(third - txx);
      zrhs(m,iaxx+1,k,j,i) += fa*(-txy);
      zrhs(m,iaxx+2,k,j,i) += fa*(-txz);
      zrhs(m,iaxx+3,k,j,i) += fa*(third - tyy);
      zrhs(m,iaxx+4,k,j,i) += fa*(-tyz);
      zrhs(m,iaxx+5,k,j,i) += fa*(third - tzz);
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiWriteState
//! \brief text record of the lockstep data next to a dump, <basename>.sf.<number>.modes:
//! the backgrounds, and per shell, field I and quantum mode alpha the mode function, its
//! derivative and the factor S_I^alpha L^(-3/2) of the source

void ScalarField::MultiWriteState(Real time, int number) {
  const int n = nfields;
  char fname[512];
  std::snprintf(fname, sizeof(fname), "%s.sf.%05d.modes", basename.c_str(), number);
  std::FILE *fp = std::fopen(fname, "w");
  if (fp == nullptr) { MultiFatal(std::string("cannot open ") + fname); }
  std::fprintf(fp, "# time %.17e  lockstep time %.17e  alpha epoch %llu  nfields %d\n",
               time, y0[0], static_cast<unsigned long long>(alpha_epoch), n);
  std::fprintf(fp, "# ln_a %.17e  phi_b Pi_b of every field:", y0[3]);
  for (int f=0; f<n; ++f) {
    std::fprintf(fp, " %.17e %.17e", (f == 0) ? y0[1] : y0[2+2*f],
                 (f == 0) ? y0[2] : y0[3+2*f]);
  }
  std::fprintf(fp, "\n");
  std::fprintf(fp, "# H %.17e  a %.17e  eps1 %.17e  eps2 %.17e\n", stage_hub, stage_a,
               stage_eps1, stage_eps2);
  std::fprintf(fp, "# kick factors: Pi %.17e  Khat %.17e  At %.17e\n", kick_pi_fac,
               kick_k_fac, kick_a_fac);
  std::fprintf(fp, "# n2  I  alpha  Re_u  Im_u  Re_du  Im_du  Re_src  Im_src\n");
  auto hr = Kokkos::create_mirror_view(msh_re);
  auto hi = Kokkos::create_mirror_view(msh_im);
  Kokkos::deep_copy(hr, msh_re);
  Kokkos::deep_copy(hi, msh_im);
  for (int s=0; s<nshell; ++s) {
    for (int i=0; i<n; ++i) {
      for (int al=0; al<n; ++al) {
        const int iu = iq0 + 4*(n*n*s + i*n + al);
        std::fprintf(fp, "%d %d %d %.17e %.17e %.17e %.17e %.17e %.17e\n", shell_n2[s],
                     i + 1, al + 1, y0[iu], y0[iu+1], y0[iu+2], y0[iu+3], hr(i,al,s),
                     hi(i,al,s));
      }
    }
  }
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiHistoryColumns
//! \brief columns of fields 2..n behind those of <basename>.sf.hst (no line end): per
//! field <phi>, <Pi>, rms(phi - <phi>), rms(Pi - <Pi>), phi_b, Pi_b of the lockstep data

void ScalarField::MultiHistoryColumns(std::FILE *fp, bool header) {
  const int n = nfields;
  if (header) {
    for (int f=1; f<n; ++f) {
      const int c = 22 + 6*(f - 1);
      std::fprintf(fp, " [%d]=<phi%d> [%d]=<Pi%d> [%d]=rms(phi%d-<phi%d>) "
                   "[%d]=rms(Pi%d-<Pi%d>) [%d]=phi%d_b [%d]=Pi%d_b", c, f + 1, c + 1,
                   f + 1, c + 2, f + 1, f + 1, c + 3, f + 1, f + 1, c + 4, f + 1, c + 5,
                   f + 1);
    }
    return;
  }
  Real mphi[kSfMaxFields], mpi[kSfMaxFields], rphi[kSfMaxFields], rpi[kSfMaxFields];
  MultiMeans(mphi, mpi, rphi, rpi);
  const bool ny = (static_cast<int>(y0.size()) >= 2 + 2*n);
  for (int f=1; f<n; ++f) {
    std::fprintf(fp, " %.17e %.17e %.17e %.17e %.17e %.17e", mphi[f], mpi[f], rphi[f],
                 rpi[f], ny ? y0[2+2*f] : 0.0, ny ? y0[3+2*f] : 0.0);
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiCalcRHST
//! \brief d_t phi_I and d_t Pi_I of every field (the expressions of CalcRHS,
//! scalar_field_rhs.cpp, field by field, with dV/dphi_I of the common potential), the
//! stochastic sources of Pi_I of this stage, and the Kreiss-Oliger dissipation

template <int NGHOST>
void ScalarField::MultiCalcRHST(Driver *pdriver, int stage) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  int &is = indcs.is; int &ie = indcs.ie;
  int &js = indcs.js; int &je = indcs.je;
  int &ks = indcs.ks; int &ke = indcs.ke;
  int nmb = pmy_pack->nmb_thispack;

  auto &z4c = pmy_pack->pz4c->z4c;
  const Real chi_psi_power = pmy_pack->pz4c->opt.chi_psi_power;
  const Real chi_div_floor = pmy_pack->pz4c->opt.chi_div_floor;
  auto &u0_ = u0;
  auto &u_rhs_ = u_rhs;
  const SfMultiPotential mp = mpot;
  auto tab = mpot_tab.d_view;
  const int nf = nfields;

  // stochastic sources of this stage (NoiseStage has prepared the fields)
  const bool noise_ms = noise_ready && nopt.model == kNoiseMS && nopt.kick_pi;
  const Real kick_pi = kick_pi_fac;
  auto noise = u_noise;

  par_for("sf multi rhs loop",DevExeSpace(),0,nmb-1,ks,ke,js,je,is,ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dphi_d;    // field 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dalpha_d;  // lapse 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> dchi_d;    // chi 1st drvts
    AthenaPointTensor<Real, TensorSymm::NONE, 3, 1> Gamma_u;   // Gamma from the metric
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> ddphi_dd;  // field 2nd drvts
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> g_uu;      // inverse of conf. metric
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 3> dg_ddd;    // metric 1st drvts
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 3> Gamma_ddd; // Christoffel 1st kind

    Real idx[] = {1/size.d_view(m).dx1, 1/size.d_view(m).dx2, 1/size.d_view(m).dx3};

    // derivatives of the metric
    for(int a = 0; a < 3; ++a) {
      dalpha_d(a) = Dx<NGHOST>(a, idx, z4c.alpha, m,k,j,i);
      dchi_d(a)   = Dx<NGHOST>(a, idx, z4c.chi,   m,k,j,i);
    }
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b)
    for(int c = 0; c < 3; ++c) {
      dg_ddd(c,a,b) = Dx<NGHOST>(c, idx, z4c.g_dd, m,a,b,k,j,i);
    }

    // inverse conformal metric and its contracted Christoffel symbols
    const Real detg = adm::SpatialDet(z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i),
                                      z4c.g_dd(m,0,2,k,j,i), z4c.g_dd(m,1,1,k,j,i),
                                      z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i));
    adm::SpatialInv(1.0/detg,
               z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i), z4c.g_dd(m,0,2,k,j,i),
               z4c.g_dd(m,1,1,k,j,i), z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i),
               &g_uu(0,0), &g_uu(0,1), &g_uu(0,2),
               &g_uu(1,1), &g_uu(1,2), &g_uu(2,2));
    for(int c = 0; c < 3; ++c)
    for(int a = 0; a < 3; ++a)
    for(int b = a; b < 3; ++b) {
      Gamma_ddd(c,a,b) = 0.5*(dg_ddd(a,b,c) + dg_ddd(b,a,c) - dg_ddd(c,a,b));
    }
    Gamma_u.ZeroClear();
    for(int a = 0; a < 3; ++a)
    for(int b = 0; b < 3; ++b)
    for(int c = 0; c < 3; ++c)
    for(int d = 0; d < 3; ++d) {
      Gamma_u(a) += g_uu(b,c)*g_uu(a,d)*Gamma_ddd(d,b,c);
    }

    // conformal factor
    const Real chi_guarded = (z4c.chi(m,k,j,i) > chi_div_floor)
                             ? z4c.chi(m,k,j,i) : chi_div_floor;
    const Real oopsi4 = pow(chi_guarded, -4./chi_psi_power);
    const Real K = z4c.vKhat(m,k,j,i) + 2.*z4c.vTheta(m,k,j,i);
    const Real alpha = z4c.alpha(m,k,j,i);

    // gradient of the common potential at the fields of this cell
    Real ph[kSfMaxFields], dv[kSfMaxFields], v;
    for (int f=0; f<nf; ++f) { ph[f] = u0_(m,2*f,k,j,i); }
    SfMultiPotentialEval(mp, tab, ph, v, dv);

    for (int f=0; f<nf; ++f) {
      const int iphi = 2*f, ipi = 2*f + 1;
      for(int a = 0; a < 3; ++a) {
        dphi_d(a) = Dx<NGHOST>(a, idx, u0_, m,iphi,k,j,i);
      }
      for(int a = 0; a < 3; ++a) {
        ddphi_dd(a,a) = Dxx<NGHOST>(a, idx, u0_, m,iphi,k,j,i);
        for(int b = a + 1; b < 3; ++b) {
          ddphi_dd(a,b) = Dxy<NGHOST>(a, b, idx, u0_, m,iphi,k,j,i);
        }
      }
      // advective derivatives along the shift
      Real Lphi = 0.0, LPi = 0.0;
      for(int a = 0; a < 3; ++a) {
        Lphi += Lx<NGHOST>(a, idx, z4c.beta_u, u0_, m,a,iphi,k,j,i);
        LPi  += Lx<NGHOST>(a, idx, z4c.beta_u, u0_, m,a,ipi,k,j,i);
      }
      // Laplacian of the field with the physical metric, times psi^4; d_i alpha d^i phi
      Real lap = 0.0, dadphi = 0.0;
      for(int a = 0; a < 3; ++a) {
        lap -= Gamma_u(a)*dphi_d(a);
        for(int b = 0; b < 3; ++b) {
          lap += g_uu(a,b)*(ddphi_dd(a,b)
                            + 2.0*dchi_d(a)/(chi_guarded*chi_psi_power)*dphi_d(b));
          dadphi += g_uu(a,b)*dalpha_d(a)*dphi_d(b);
        }
      }
      const Real Pi = u0_(m,ipi,k,j,i);
      u_rhs_(m,iphi,k,j,i) = Lphi + alpha*Pi;
      u_rhs_(m,ipi,k,j,i) = LPi + alpha*(oopsi4*lap + K*Pi - dv[f]) + oopsi4*dadphi;
      if (noise_ms) {
        u_rhs_(m,ipi,k,j,i) += kick_pi*noise(m,f,k,j,i);
      }
    }
  });

  // dissipation, as for the spacetime variables
  if (diss != 0.0) {
    Real &diss_ = diss;
    par_for("sf multi K-O Dissipation",
    DevExeSpace(),0,nmb-1,0,2*nf-1,ks,ke,js,je,is,ie,
    KOKKOS_LAMBDA(const int m, const int n, const int k, const int j, const int i) {
      Real idx[] = {1/size.d_view(m).dx1, 1/size.d_view(m).dx2, 1/size.d_view(m).dx3};
      for(int a = 0; a < 3; ++a) {
        u_rhs_(m,n,k,j,i) += Diss<NGHOST>(a, idx, u0_, m, n, k, j, i)*diss_;
      }
    });
  }
}

void ScalarField::MultiCalcRHS(Driver *pdriver, int stage) {
  switch (pmy_pack->pmesh->mb_indcs.ng) {
    case 2: MultiCalcRHST<2>(pdriver, stage); break;
    case 3: MultiCalcRHST<3>(pdriver, stage); break;
    case 4: MultiCalcRHST<4>(pdriver, stage); break;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiAssembleSourcesT
//! \brief E, S_i, S_ij of all fields plus the sources of the other matter modules into
//! Tmunu::tmunu_tot (as AssembleSourcesT, scalar_field_rhs.cpp)

template <int NGHOST>
void ScalarField::MultiAssembleSourcesT(const bool stage_sources) {
  auto &indcs = pmy_pack->pmesh->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  int &is = indcs.is; int &ie = indcs.ie;
  int &js = indcs.js; int &je = indcs.je;
  int &ks = indcs.ks; int &ke = indcs.ke;
  int nmb = pmy_pack->nmb_thispack;

  auto &z4c = pmy_pack->pz4c->z4c;
  const Real chi_psi_power = pmy_pack->pz4c->opt.chi_psi_power;
  const Real chi_div_floor = pmy_pack->pz4c->opt.chi_div_floor;
  auto &u0_ = u0;
  const SfMultiPotential mp = mpot;
  auto tab = mpot_tab.d_view;
  const int nf = nfields;

  Tmunu *ptm = pmy_pack->ptmunu;
  const bool mdens = stage_sources && ptm->step_density;
  const Real lam8 = mdens ? ptm->lambda8pi : 0.0;
  Tmunu::Tmunu_vars oth = mdens ? ptm->tmunu_step : ptm->tmunu;
  Tmunu::Tmunu_vars tot = ptm->tmunu_tot;

  par_for("sf multi tmunu loop",DevExeSpace(),0,nmb-1,ks,ke,js,je,is,ie,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    AthenaPointTensor<Real, TensorSymm::SYM2, 3, 2> g_uu;

    Real idx[] = {1/size.d_view(m).dx1, 1/size.d_view(m).dx2, 1/size.d_view(m).dx3};
    const Real detg = adm::SpatialDet(z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i),
                                      z4c.g_dd(m,0,2,k,j,i), z4c.g_dd(m,1,1,k,j,i),
                                      z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i));
    adm::SpatialInv(1.0/detg,
               z4c.g_dd(m,0,0,k,j,i), z4c.g_dd(m,0,1,k,j,i), z4c.g_dd(m,0,2,k,j,i),
               z4c.g_dd(m,1,1,k,j,i), z4c.g_dd(m,1,2,k,j,i), z4c.g_dd(m,2,2,k,j,i),
               &g_uu(0,0), &g_uu(0,1), &g_uu(0,2),
               &g_uu(1,1), &g_uu(1,2), &g_uu(2,2));
    const Real chi_guarded = (z4c.chi(m,k,j,i) > chi_div_floor)
                             ? z4c.chi(m,k,j,i) : chi_div_floor;
    const Real oopsi4 = pow(chi_guarded, -4./chi_psi_power);
    // 1/sqrt(gamma) of this stage for sources given as densities
    const Real mfac = mdens ? pow(chi_guarded, -6./chi_psi_power) : 1.0;

    // sums over the fields: Pi^2, |grad phi|^2, Pi d_i phi, d_i phi d_j phi
    Real ph[kSfMaxFields], dv[kSfMaxFields], v;
    Real pi2 = 0.0, dphi2 = 0.0;
    Real sd[3] = {0.0, 0.0, 0.0};
    Real sdd[3][3] = {{0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}, {0.0, 0.0, 0.0}};
    for (int f=0; f<nf; ++f) {
      Real dphi[3];
      for(int a = 0; a < 3; ++a) {
        dphi[a] = Dx<NGHOST>(a, idx, u0_, m,2*f,k,j,i);
      }
      const Real Pi = u0_(m,2*f+1,k,j,i);
      ph[f] = u0_(m,2*f,k,j,i);
      pi2 += Pi*Pi;
      for(int a = 0; a < 3; ++a) {
        sd[a] -= Pi*dphi[a];
        for(int b = 0; b < 3; ++b) {
          dphi2 += oopsi4*g_uu(a,b)*dphi[a]*dphi[b];
          sdd[a][b] += dphi[a]*dphi[b];
        }
      }
    }
    SfMultiPotentialEval(mp, tab, ph, v, dv);

    // coefficient of gamma_ij in S_ij, including the vacuum energy of the other modules
    const Real pres = 0.5*pi2 - 0.5*dphi2 - v - lam8;

    tot.E(m,k,j,i) = mfac*oth.E(m,k,j,i) + lam8 + 0.5*pi2 + 0.5*dphi2 + v;
    for(int a = 0; a < 3; ++a) {
      tot.S_d(m,a,k,j,i) = mfac*oth.S_d(m,a,k,j,i) + sd[a];
      for(int b = a; b < 3; ++b) {
        tot.S_dd(m,a,b,k,j,i) = mfac*oth.S_dd(m,a,b,k,j,i) + sdd[a][b]
                              + pres*z4c.g_dd(m,a,b,k,j,i)/oopsi4;
      }
    }
  });
}

void ScalarField::MultiAssembleSources(const bool stage_sources) {
  switch (pmy_pack->pmesh->mb_indcs.ng) {
    case 2: MultiAssembleSourcesT<2>(stage_sources); break;
    case 3: MultiAssembleSourcesT<3>(stage_sources); break;
    case 4: MultiAssembleSourcesT<4>(stage_sources); break;
  }
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiHomogeneous
//! \brief problem generator scalar_field with several fields (after its loop for field 1,
//! before the Z4c variables are formed): fields 2..n on all cells from <problem>
//! phi0_<I>, pi0_<I>, and
//!   id = wave        amp_<I>: a plane wave of field I with the wave vector of field 1
//!                    and omega_<I> (default sqrt(k^2 + V_II) at the homogeneous values);
//!   id = flrw, stochastic   K = -sqrt(24 pi (sum_I Pi_I^2/2 + V)) of the whole content.

void ScalarField::MultiHomogeneous(ParameterInput *pin, const int kind) {
  if (kind == 2) {
    MultiFatal("<problem> id = plane is a solution of the constraints for one field");
  }
  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  auto &size = pmy_pack->pmb->mb_size;
  const int n = nfields;
  Real ph0[kSfMaxFields], pi0[kSfMaxFields], amp[kSfMaxFields], om[kSfMaxFields];
  Real dv0[kSfMaxFields], v0;
  ph0[0] = pin->GetReal("problem", "phi0");
  pi0[0] = pin->GetReal("problem", "pi0");
  amp[0] = 0.0;
  om[0] = 0.0;
  for (int f=1; f<n; ++f) {
    ph0[f] = pin->GetOrAddReal("problem", FieldKey("phi0", f + 1), 0.0);
    pi0[f] = pin->GetOrAddReal("problem", FieldKey("pi0", f + 1), 0.0);
    amp[f] = 0.0;
    om[f] = 0.0;
  }
  const Real gx1 = pm->mesh_size.x1min, gx2 = pm->mesh_size.x2min;
  const Real gx3 = pm->mesh_size.x3min;
  const Real kw1 = 2.0*M_PI*pin->GetInteger("problem", "n1")/(pm->mesh_size.x1max - gx1);
  const Real kw2 = 2.0*M_PI*pin->GetInteger("problem", "n2")/(pm->mesh_size.x2max - gx2);
  const Real kw3 = 2.0*M_PI*pin->GetInteger("problem", "n3")/(pm->mesh_size.x3max - gx3);
  if (kind == 0) {
    Real d2[kSfMaxFields][kSfMaxFields];
    SfMultiPotentialD2(mpot, mpot_tab.h_view, ph0, d2);
    for (int f=1; f<n; ++f) {
      amp[f] = pin->GetOrAddReal("problem", FieldKey("amp", f + 1), 0.0);
      om[f] = pin->GetOrAddReal("problem", FieldKey("omega", f + 1),
                                std::sqrt(kw1*kw1 + kw2*kw2 + kw3*kw3 + d2[f][f]));
    }
  }
  SfMultiPotentialEval(mpot, mpot_tab.h_view, ph0, v0, dv0);
  Real p2 = 0.0;
  for (int f=0; f<n; ++f) { p2 += pi0[f]*pi0[f]; }
  const Real trk = -std::sqrt(24.0*M_PI*(0.5*p2 + v0));
  const bool set_k = (kind == 1 || kind == 3);

  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int ng = indcs.ng;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int n1 = nx1 + 2*ng, n2 = nx2 + 2*ng, n3 = nx3 + 2*ng;
  const int nmb = pmy_pack->nmb_thispack;
  auto &adm = pmy_pack->padm->adm;
  auto u0_ = u0;
  const Real p1 = ph0[1], p2f = ph0[2], p3 = ph0[3];
  const Real q1 = pi0[1], q2 = pi0[2], q3 = pi0[3];
  const Real a1 = amp[1], a2 = amp[2], a3 = amp[3];
  const Real o1 = om[1], o2 = om[2], o3 = om[3];
  par_for("sf_multi_pgen", DevExeSpace(), 0, nmb-1, 0, n3-1, 0, n2-1, 0, n1-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real x = CellCenterX(i-is, nx1, size.d_view(m).x1min, size.d_view(m).x1max);
    const Real y = CellCenterX(j-js, nx2, size.d_view(m).x2min, size.d_view(m).x2max);
    const Real z = CellCenterX(k-ks, nx3, size.d_view(m).x3min, size.d_view(m).x3max);
    const Real phase = kw1*(x - gx1) + kw2*(y - gx2) + kw3*(z - gx3);
    const Real pf[kSfMaxFields] = {0.0, p1, p2f, p3};
    const Real qf[kSfMaxFields] = {0.0, q1, q2, q3};
    const Real af[kSfMaxFields] = {0.0, a1, a2, a3};
    const Real of[kSfMaxFields] = {0.0, o1, o2, o3};
    for (int f=1; f<n; ++f) {
      u0_(m,2*f,k,j,i) = pf[f] + af[f]*cos(phase);
      u0_(m,2*f+1,k,j,i) = qf[f] + af[f]*of[f]*sin(phase);
    }
    if (set_k) {
      for (int a=0; a<3; ++a) { adm.vK_dd(m,a,a,k,j,i) = trk/3.0; }
    }
  });
}

//----------------------------------------------------------------------------------------
//! \fn void ScalarField::MultiInitialSlice
//! \brief initial slice of several fields (called from InitialSlice; equations at the
//! top of this file): adds the perturbations to the homogeneous data of the problem
//! generator on the active cells

void ScalarField::MultiInitialSlice(ParameterInput *pin, const bool windowed,
                                    const bool stencil) {
  Mesh *pm = pmy_pack->pmesh;
  const int n = nfields;
  // tables, amplitudes of epoch 0, mode matrices; the background of the lockstep data is
  // that of the problem generator (the box means carry the rounding of a sum)
  NoiseSetup(false);
  slice_done = true;
  y0[1] = pin->GetReal("problem", "phi0");
  y0[2] = pin->GetReal("problem", "pi0");
  y0[3] = 0.0;      // a = 1: the problem generator sets psi = 1
  for (int f=1; f<n; ++f) {
    y0[2+2*f] = pin->GetOrAddReal("problem", FieldKey("phi0", f + 1), 0.0);
    y0[3+2*f] = pin->GetOrAddReal("problem", FieldKey("pi0", f + 1), 0.0);
  }
  Real bg[8], phib[kSfMaxFields], pib[kSfMaxFields], dvb[kSfMaxFields];
  MultiBackground(y0, bg, phib, pib, dvb);
  const Real hub = bg[3], a = bg[4], eps1 = bg[5], eps2 = bg[6];
  if (!(hub > 0.0)) { MultiFatal("the background of the initial slice has H <= 0"); }

  const Real len = pm->mesh_size.x1max - pm->mesh_size.x1min;
  const Real kf = 2.0*M_PI/len;
  const Real norm = 1.0/(len*std::sqrt(len));
  const int nroot = pm->mesh_indcs.nx1;
  const Real hroot = len/static_cast<Real>(nroot);
  const int ng = pm->mb_indcs.ng;

  // ---- shell factors of A_I^alpha = W u and B_I^alpha = (W u)'
  const std::size_t nent = static_cast<std::size_t>(nshell)*n*n;
  std::vector<Real> a_re(nent), a_im(nent), b_re(nent), b_im(nent);
  std::vector<Real> var(n, 0.0);
  auto hsh = Kokkos::create_mirror_view(mode_shell);
  Kokkos::deep_copy(hsh, mode_shell);
  std::vector<int> shell_count(nshell, 0);
  for (int q=0; q<nmode; ++q) { ++shell_count[hsh(q)]; }
  for (int s=0; s<nshell; ++s) {
    Real w = 1.0, w1 = 0.0;
    if (windowed) {
      const Real k = kf*std::sqrt(static_cast<Real>(shell_n2[s]));
      const Real x = nopt.sharpness*std::log(nopt.sigma*a*hub/k);
      const Real ch = std::cosh(x);
      w = 0.5*(1.0 + std::tanh(x));
      w1 = 0.5*nopt.sharpness*hub*(1.0 - eps1)/(ch*ch);
    }
    for (int e=0; e<n*n; ++e) {
      const int iu = iq0 + 4*(n*n*s + e);
      const std::size_t c = static_cast<std::size_t>(n)*n*s + e;
      a_re[c] = norm*w*y0[iu];
      a_im[c] = norm*w*y0[iu+1];
      b_re[c] = norm*(w1*y0[iu] + w*y0[iu+2]);
      b_im[c] = norm*(w1*y0[iu+1] + w*y0[iu+3]);
      // expected variance of A_I (both partners of a mode), for the message
      var[e/n] += 2.0*shell_count[s]*(a_re[c]*a_re[c] + a_im[c]*a_im[c]);
    }
  }

  // ---- real factor of Psi for every mode: -4 pi a^2/k^2
  DvceArray2D<Real> proj_psi("sf_mslice_proj", nfld, nmode);
  {
    auto hp = Kokkos::create_mirror_view(proj_psi);
    for (int q=0; q<nmode; ++q) {
      Real k2 = 0.0;
      for (int d=0; d<3; ++d) {
        const Real kh = 2.0*M_PI*static_cast<Real>(mode_n[3*q+d])
                        /static_cast<Real>(nroot);
        k2 += (stencil ? MultiSecondSymbol(kh, ng) : kh*kh)/(hroot*hroot);
      }
      for (int f=0; f<nfld; ++f) { hp(f,q) = -4.0*M_PI*a*a/k2; }
    }
    Kokkos::deep_copy(proj_psi, hp);
  }

  // ---- 2 n + 1 fields by the synthesis of the stochastic sources, in three passes
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  DvceArray5D<Real> wa("sf_mslice_a", nmb, n, nx3, nx2, nx1);
  DvceArray5D<Real> wb("sf_mslice_b", nmb, n, nx3, nx2, nx1);
  DvceArray5D<Real> wp("sf_mslice_psi", nmb, 1, nx3, nx2, nx1);
  Real dpi[kSfMaxFields];   // Pi_I' + eps1 H Pi_I
  for (int f=0; f<n; ++f) { dpi[f] = -3.0*hub*pib[f] - dvb[f] + eps1*hub*pib[f]; }

  const int nf_keep = msyn_nf;
  DvceArray2D<Real> proj_keep = proj;
  auto hr = Kokkos::create_mirror_view(msh_re);
  auto hi = Kokkos::create_mirror_view(msh_im);
  for (int pass=0; pass<3; ++pass) {
    for (int s=0; s<nshell; ++s) {
      for (int al=0; al<n; ++al) {
        Real pr = 0.0, pim = 0.0;
        for (int f=0; f<n; ++f) {
          const std::size_t c = static_cast<std::size_t>(n)*n*s + f*n + al;
          if (pass == 0) {
            hr(f,al,s) = a_re[c];
            hi(f,al,s) = a_im[c];
          } else if (pass == 1) {
            hr(f,al,s) = b_re[c];
            hi(f,al,s) = b_im[c];
          }
          pr += pib[f]*b_re[c] - dpi[f]*a_re[c];
          pim += pib[f]*b_im[c] - dpi[f]*a_im[c];
        }
        if (pass == 2) {
          hr(0,al,s) = pr;
          hi(0,al,s) = pim;
        }
      }
    }
    Kokkos::deep_copy(msh_re, hr);
    Kokkos::deep_copy(msh_im, hi);
    msyn_nf = (pass == 2) ? 1 : n;
    if (pass == 2) { proj = proj_psi; }
    MultiSynthesize();
    auto noise = u_noise;
    auto dst = (pass == 0) ? wa : ((pass == 1) ? wb : wp);
    const int nc = msyn_nf;
    par_for("sf_mslice_copy", DevExeSpace(), 0, nmb-1, 0, nc-1, 0, nx3-1, 0, nx2-1,
            0, nx1-1,
    KOKKOS_LAMBDA(const int m, const int f, const int k, const int j, const int i) {
      dst(m,f,k,j,i) = noise(m,f,k+ks,j+js,i+is);
    });
  }
  msyn_nf = nf_keep;
  proj = proj_keep;

  // ---- the perturbed slice
  auto u0_ = u0;
  auto z0 = pmy_pack->pz4c->u0;
  const int ichi = z4c::Z4c::I_Z4C_CHI, ikh = z4c::Z4c::I_Z4C_KHAT;
  const Real p = pmy_pack->pz4c->opt.chi_psi_power;
  const Real fourpi_h = 4.0*M_PI/hub;
  Real c_phi[kSfMaxFields], c_psi[kSfMaxFields], c_pi[kSfMaxFields];
  for (int f=0; f<kSfMaxFields; ++f) {
    c_phi[f] = (f < n) ? pib[f]/hub : 0.0;                              // Pi_I/H
    c_psi[f] = (f < n) ? (-3.0*hub*pib[f] - dvb[f])/hub + eps1*pib[f] : 0.0;
    c_pi[f] = (f < n) ? pib[f] : 0.0;
  }
  const Real e0 = c_phi[0], e1 = c_phi[1], e2 = c_phi[2], e3 = c_phi[3];
  const Real s0 = c_psi[0], s1 = c_psi[1], s2 = c_psi[2], s3 = c_psi[3];
  const Real r0 = c_pi[0], r1 = c_pi[1], r2 = c_pi[2], r3 = c_pi[3];
  par_for("sf_mslice", DevExeSpace(), 0, nmb-1, 0, nx3-1, 0, nx2-1, 0, nx1-1,
  KOKKOS_LAMBDA(const int m, const int k, const int j, const int i) {
    const Real cph[kSfMaxFields] = {e0, e1, e2, e3};
    const Real cps[kSfMaxFields] = {s0, s1, s2, s3};
    const Real cpi[kSfMaxFields] = {r0, r1, r2, r3};
    const Real psi = wp(m,0,k,j,i);
    Real dphi[kSfMaxFields];
    Real sum = 0.0;
    for (int f=0; f<n; ++f) {
      dphi[f] = wa(m,f,k,j,i) - cph[f]*psi;
      sum += cpi[f]*dphi[f];
    }
    for (int f=0; f<n; ++f) {
      u0_(m,2*f,k+ks,j+js,i+is) += dphi[f];
      u0_(m,2*f+1,k+ks,j+js,i+is) += wb(m,f,k,j,i) - cps[f]*psi - fourpi_h*cpi[f]*sum;
    }
    z0(m,ikh,k+ks,j+js,i+is) += 12.0*M_PI*sum;
    z0(m,ichi,k+ks,j+js,i+is) *= (1.0 - 0.5*p*psi);
  });

  // tensor part of the slice (scalar_field_noise_tensor.cpp): gt_ij and At_ij
  if (tens_active) { NoiseTensorSlice(windowed); }

  if (global_variable::my_rank == 0) {
    std::printf("ScalarField: initial slice of %d fields with the perturbations of %d "
                "modes (window %s, k^2 %s): H = %.6e, eps1 = %.6e, eps2 = %.6e, expected "
                "rms of Q^>:", n, nmode, windowed ? "on" : "off",
                stencil ? "stencil" : "continuum", hub, eps1, eps2);
    for (int f=0; f<n; ++f) { std::printf(" %.3e", std::sqrt(var[f])); }
    std::printf("\n");
  }
}

template void ScalarField::MultiCalcRHST<2>(Driver *pdriver, int stage);
template void ScalarField::MultiCalcRHST<3>(Driver *pdriver, int stage);
template void ScalarField::MultiCalcRHST<4>(Driver *pdriver, int stage);
template void ScalarField::MultiAssembleSourcesT<2>(const bool stage_sources);
template void ScalarField::MultiAssembleSourcesT<3>(const bool stage_sources);
template void ScalarField::MultiAssembleSourcesT<4>(const bool stage_sources);

} // namespace scalarfield
