//========================================================================================
// AthenaXXX astrophysical plasma code
// Copyright(C) 2020 James M. Stone <jmstone@ias.edu> and the Athena code team
// Licensed under the 3-clause BSD License (the "LICENSE")
//========================================================================================
//! \file maxwell_io.cpp
//! \brief Startup initialization, double-precision binary dumps (<basename>.em.NNNNN.dump),
//! and companion restart I/O (<restart>.em) for the curved-space Maxwell module.

#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>

#include "athena.hpp"
#include "globals.hpp"
#include "mesh/mesh.hpp"
#include "z4c/z4c.hpp"
#include "z4c/tmunu.hpp"
#include "maxwell/maxwell.hpp"

namespace maxwell {

namespace {
void IoFatal(const std::string &msg) {
  std::cout << "### FATAL ERROR in maxwell_io.cpp" << std::endl << msg << std::endl;
  std::exit(EXIT_FAILURE);
}

std::string RestartPath(const std::string &fname) {
  if (global_variable::nranks > 1) {
    return fname + ".r" + std::to_string(global_variable::my_rank);
  }
  return fname;
}
} // namespace

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::Startup
//! \brief Called once from Driver::Initialize after ghost zones are synced and after
//! NrpicStartup and ScalarField::Startup have populated initial currents and Tmunu.

void Maxwell::Startup(bool res_flag) {
  Mesh *pm = pmy_pack->pmesh;
  if (opt.dec_staggered && !res_flag) {
    if (!dec_faces_initialized_) {
      InitDecFromCellCentered();
      ExchangeFieldGhosts();
    }
    if (opt.dec_project_init) {
      ProjectDivB();
      ProjectGaussLaw();
      ExchangeFieldGhosts();
    }
  }
  SaveOldState();

  // If coupled to Z4c, assemble total stress-energy (particles + scalar + EM) and
  // refresh ADM metric and constraints at t = t_0.
  z4c::Z4c *pz4c = pmy_pack->pz4c;
  if (pz4c != nullptr && opt.couple) {
    pz4c->Z4cToADM(pmy_pack);
    switch (pm->mb_indcs.ng) {
      case 2: pz4c->ADMConstraints<2>(pmy_pack); break;
      case 3: pz4c->ADMConstraints<3>(pmy_pack); break;
      case 4: pz4c->ADMConstraints<4>(pmy_pack); break;
    }
  }

  if (res_flag) {
    ComputeDiagnostics();
    return;
  }

  dump_number = 0;
  dump_next_time = pm->time + opt.dump_dt;
  if (opt.hist_dcycle > 0) {
    WriteHistory(pm->time, pm->ncycle, true);
  } else {
    ComputeDiagnostics();
  }
  if (opt.dump_dcycle > 0 || opt.dump_dt > 0.0) {
    WriteDump(pm->time);
  }
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::WriteDump
//! \brief Write active-cell double-precision binary dump:
//!   8 bytes "NREMDMP1"; int64 nmb, nx1, nx2, nx3, nvar(14), cycle; double time;
//!   per MeshBlock: int64 level, lx1, lx2, lx3; double x1min..x3max;
//!   14 arrays of nx3*nx2*nx1 doubles (Ex,Ey,Ez,Bx,By,Bz,Psi,Phi,rhoQ,Jx,Jy,Jz,divE,divB).

void Maxwell::WriteDump(Real time) {
  ComputeDivergences();

  Mesh *pm = pmy_pack->pmesh;
  auto &indcs = pm->mb_indcs;
  const int is = indcs.is, js = indcs.js, ks = indcs.ks;
  const int nx1 = indcs.nx1, nx2 = indcs.nx2, nx3 = indcs.nx3;
  const int nmb = pmy_pack->nmb_thispack;
  const int cycle = (time > pm->time) ? pm->ncycle + 1 : pm->ncycle;
  const int nvar = nmaxwell + nemj + nemdiv;  // 14

  auto hu = Kokkos::create_mirror_view(u0);
  Kokkos::deep_copy(hu, u0);
  auto hj = Kokkos::create_mirror_view(u_j);
  Kokkos::deep_copy(hj, u_j);
  auto hd = Kokkos::create_mirror_view(u_div);
  Kokkos::deep_copy(hd, u_div);
  auto &size = pmy_pack->pmb->mb_size;

  char fname[512];
  if (global_variable::nranks > 1) {
    std::snprintf(fname, sizeof(fname), "%s.em.%05d.r%05d.dump",
                  basename.c_str(), dump_number, global_variable::my_rank);
  } else {
    std::snprintf(fname, sizeof(fname), "%s.em.%05d.dump",
                  basename.c_str(), dump_number);
  }
  std::FILE *fp = std::fopen(fname, "wb");
  if (fp == nullptr) {
    IoFatal(std::string("cannot open ") + fname);
  }

  const char magic[8] = {'N', 'R', 'E', 'M', 'D', 'M', 'P', '1'};
  std::fwrite(magic, 1, 8, fp);
  const std::int64_t head[6] = {nmb, nx1, nx2, nx3, nvar, cycle};
  std::fwrite(head, sizeof(std::int64_t), 6, fp);
  const double t = static_cast<double>(time);
  std::fwrite(&t, sizeof(double), 1, fp);

  std::vector<double> buf(static_cast<std::size_t>(nx1) * nx2 * nx3);
  for (int m = 0; m < nmb; ++m) {
    const LogicalLocation &ll = pm->lloc_eachmb[pmy_pack->gids + m];
    const std::int64_t loc[4] = {ll.level - pm->root_level, ll.lx1, ll.lx2, ll.lx3};
    std::fwrite(loc, sizeof(std::int64_t), 4, fp);
    const double ext[6] = {
      size.h_view(m).x1min, size.h_view(m).x1max,
      size.h_view(m).x2min, size.h_view(m).x2max,
      size.h_view(m).x3min, size.h_view(m).x3max
    };
    std::fwrite(ext, sizeof(double), 6, fp);

    for (int v = 0; v < nvar; ++v) {
      std::size_t c = 0;
      for (int k = ks; k < ks + nx3; ++k) {
        for (int j = js; j < js + nx2; ++j) {
          for (int i = is; i < is + nx1; ++i) {
            double val = 0.0;
            if (v < nmaxwell) {
              val = static_cast<double>(hu(m, v, k, j, i));
            } else if (v < nmaxwell + nemj) {
              val = static_cast<double>(hj(m, v - nmaxwell, k, j, i));
            } else {
              val = static_cast<double>(hd(m, v - nmaxwell - nemj, k, j, i));
            }
            buf[c++] = val;
          }
        }
      }
      std::fwrite(buf.data(), sizeof(double), buf.size(), fp);
    }
  }
  std::fclose(fp);
  ++dump_number;
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::WriteRestart
//! \brief Write companion Maxwell restart file next to the mesh restart file

void Maxwell::WriteRestart(const std::string &fname) {
  const std::string path = RestartPath(fname);
  std::FILE *fp = std::fopen(path.c_str(), "wb");
  if (fp == nullptr) {
    IoFatal("cannot open " + path);
  }
  const char magic[8] = {'N', 'R', 'E', 'M', 'R', 'S', 'T', '1'};
  std::fwrite(magic, 1, 8, fp);
  std::int64_t dims[5];
  for (int d = 0; d < 5; ++d) {
    dims[d] = static_cast<std::int64_t>(u0.extent(d));
  }
  std::fwrite(dims, sizeof(std::int64_t), 5, fp);
  auto hu = Kokkos::create_mirror_view(Kokkos::HostSpace(), u0);
  Kokkos::deep_copy(hu, u0);
  std::fwrite(hu.data(), sizeof(Real), hu.size(), fp);
  const std::int64_t dn = dump_number;
  std::fwrite(&dn, sizeof(std::int64_t), 1, fp);
  const double dnext = static_cast<double>(dump_next_time);
  std::fwrite(&dnext, sizeof(double), 1, fp);
  if (opt.dec_staggered) {
    const char dmagic[8] = {'N', 'R', 'D', 'E', 'C', 'R', 'S', '1'};
    std::fwrite(dmagic, 1, 8, fp);
    auto write_f4 = [&](const DvceArray4D<Real> &a) {
      auto ha = Kokkos::create_mirror_view(Kokkos::HostSpace(), a);
      Kokkos::deep_copy(ha, a);
      std::fwrite(ha.data(), sizeof(Real), ha.size(), fp);
    };
    write_f4(e_face.x1f); write_f4(e_face.x2f); write_f4(e_face.x3f);
    write_f4(b_face.x1f); write_f4(b_face.x2f); write_f4(b_face.x3f);
  }
  std::fclose(fp);
}

//----------------------------------------------------------------------------------------
//! \fn void Maxwell::ReadRestart
//! \brief Read companion Maxwell restart file written by WriteRestart

void Maxwell::ReadRestart(const std::string &fname) {
  const std::string path = RestartPath(fname);
  std::FILE *fp = std::fopen(path.c_str(), "rb");
  if (fp == nullptr) {
    IoFatal("cannot open " + path);
  }
  char magic[9] = {0};
  if (std::fread(magic, 1, 8, fp) != 8 || std::strncmp(magic, "NREMRST1", 8) != 0) {
    IoFatal("bad magic in " + path);
  }
  std::int64_t dims[5];
  if (std::fread(dims, sizeof(std::int64_t), 5, fp) != 5) {
    IoFatal(path + " truncated");
  }
  for (int d = 0; d < 5; ++d) {
    if (dims[d] != static_cast<std::int64_t>(u0.extent(d))) {
      IoFatal("Maxwell array extents in " + path + " do not match mesh");
    }
  }
  auto hu = Kokkos::create_mirror_view(Kokkos::HostSpace(), u0);
  if (std::fread(hu.data(), sizeof(Real), hu.size(), fp) != hu.size()) {
    IoFatal(path + " truncated");
  }
  Kokkos::deep_copy(u0, hu);
  std::int64_t dn = 0;
  double dnext = 0.0;
  if (std::fread(&dn, sizeof(std::int64_t), 1, fp) != 1 ||
      std::fread(&dnext, sizeof(double), 1, fp) != 1) {
    IoFatal(path + " truncated");
  }
  dump_number = static_cast<int>(dn);
  dump_next_time = static_cast<Real>(dnext);
  if (opt.dec_staggered) {
    EnsureDecBuffers();
    char dmagic[9] = {0};
    if (std::fread(dmagic, 1, 8, fp) == 8 && std::strncmp(dmagic, "NRDECRS1", 8) == 0) {
      auto read_f4 = [&](DvceArray4D<Real> &a) {
        auto ha = Kokkos::create_mirror_view(Kokkos::HostSpace(), a);
        if (std::fread(ha.data(), sizeof(Real), ha.size(), fp) != ha.size()) {
          IoFatal(path + " truncated in NRDECRS1");
        }
        Kokkos::deep_copy(a, ha);
      };
      read_f4(e_face.x1f); read_f4(e_face.x2f); read_f4(e_face.x3f);
      read_f4(b_face.x1f); read_f4(b_face.x2f); read_f4(b_face.x3f);
      dec_faces_initialized_ = true;
      dec_mesh_seq_ = pmy_pack->pmesh->GetAMRLoadBalanceUpdateSeq();
    } else {
      dec_faces_initialized_ = false;
    }
  }
  std::fclose(fp);
  SaveOldState();
}

} // namespace maxwell
