"""Simulation cases of the multi-field tests (tracks/core/JOURNAL-multi-field.md, entry
2).  One registered run executes the cases of the groups named on the command line, on at
most --workers cores, each case in <outdir>/<group>/<case>/.

  python3 mf_runs.py <outdir> [--exe PATH] [--workers N] group [group ...]

Groups: w (wave, T1), a (de Sitter, T2 and T3), b (spectator, T4), c (two rolling fields,
T5 and T6), d (step convergence, T7), e (restart and tensor sector, T8 and T9), f
(potentials and level 1, T10 and T11), s (stops, T12), g (discriminating runs of journal
entry 5).
"""
import concurrent.futures
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROB = os.path.join(REPO, "problems", "scalar")
EXE = os.path.join(REPO, ".work", "build_cpu_mf", "src", "athena")


def mesh(n):
    return [f"mesh/nx1={n}", f"mesh/nx2={n}", f"mesh/nx3={n}",
            f"meshblock/nx1={n}", f"meshblock/nx2={n}", f"meshblock/nx3={n}"]


def mf(name):
    return f"scalar_field/noise_mode_file={PROB}/{name}"


DS = os.path.join(PROB, "mf_desitter.athinput")
SP = os.path.join(PROB, "mf_spectator.athinput")
DQ = os.path.join(PROB, "mf_double_quadratic.athinput")
SR = os.path.join(PROB, "sr_stochastic.athinput")
KG = os.path.join(PROB, "kg_wave.athinput")
KG2 = os.path.join(PROB, "mf_wave.athinput")
TENS = ["scalar_field/noise_tensor=true",
        f"scalar_field/noise_tensor_mode_file={PROB}/mf_double_quadratic_tensor_modes.txt"]
DQM = mf("mf_double_quadratic_modes.txt")
B_COMMON = ["time/tlim=5.0", "scalar_field/dump_dt=0.5", "scalar_field/hist_dcycle=4",
            "scalar_field/con_dcycle=4", "scalar_field/dump_noise=true"]
W2 = ["time/tlim=0.5", "scalar_field/dump_dt=0.5", "scalar_field/hist_dcycle=0"]
W1 = ["time/tlim=0.5", "scalar_field/dump_dt=0.5", "scalar_field/hist_dcycle=0"]

SR36 = [mf("sr_stochastic_modes.txt"), "time/tlim=4.5", "scalar_field/dump_dt=0.5",
        "scalar_field/hist_dcycle=4", "scalar_field/con_dcycle=4",
        "scalar_field/noise_nmax2=36"]
HOM = mesh(8) + ["time/tlim=2.0", "time/cfl_number=0.05", "scalar_field/dump_dt=2.0",
                 "scalar_field/hist_dcycle=0", "problem/amp=0.0", "problem/amp_2=0.0",
                 "problem/phi0=1.0", "problem/phi0_2=0.5"]

# group -> list of (case, deck, arguments); a deck given as (base deck, text) is the base
# deck with the text appended, written into the case directory
GROUPS = {
    "w": [
        ("w2_8", KG2, W2 + mesh(8) + ["time/cfl_number=0.025"]),
        ("w2_16", KG2, W2 + mesh(16) + ["time/cfl_number=0.05"]),
        ("w1_16", KG, W1 + mesh(16) + ["time/cfl_number=0.05"]),
    ],
    "a": [
        ("ds", DS, [mf("mf_desitter_modes.txt"), "time/tlim=4.5",
                    "scalar_field/dump_noise=true"]),
        ("dsm", DS, [mf("mf_desitter_mix_modes.txt"), "time/tlim=4.5",
                     "scalar_field/mass=0.3", "scalar_field/mass_2=0.6",
                     "scalar_field/v_int=bilinear", "scalar_field/v_int_g12=0.15"]),
    ],
    "b": [
        ("A", SR, B_COMMON + [mf("sr_stochastic_modes.txt")]),
        ("B", SP, B_COMMON + [mf("mf_spectator_modes.txt"),
                              "scalar_field/noise_mode_scale_2=0.0"]),
        ("C", SP, B_COMMON + [mf("mf_spectator_modes.txt")]),
        ("D", SP, B_COMMON + [mf("mf_spectator_modes.txt"),
                              "scalar_field/noise_mode_scale_2=2.0"]),
    ],
    "c": [
        ("p", DQ, [DQM, "time/tlim=4.5"]),
        ("m", DQ, [DQM, "time/tlim=4.5", "scalar_field/noise_mode_scale=-1.0"]),
        ("h", DQ, [DQM, "time/tlim=4.5", "scalar_field/noise_mode_scale=0.5"]),
        ("nok_p", DQ, [DQM, "time/tlim=2.0", "scalar_field/noise_kick_k=false"]),
        ("nok_m", DQ, [DQM, "time/tlim=2.0", "scalar_field/noise_kick_k=false",
                       "scalar_field/noise_mode_scale=-1.0"]),
        ("cont_p", DQ, [DQM, "time/nlim=0", "problem/slice_k2=continuum"]),
        ("cont_m", DQ, [DQM, "time/nlim=0", "problem/slice_k2=continuum",
                        "scalar_field/noise_mode_scale=-1.0"]),
    ],
    "d": [
        ("cfl1", DQ, [DQM, "time/tlim=2.0", "scalar_field/dump_dt=2.0",
                      "time/cfl_number=0.25"]),
        ("cfl2", DQ, [DQM, "time/tlim=2.0", "scalar_field/dump_dt=2.0",
                      "time/cfl_number=0.125"]),
        ("cfl4", DQ, [DQM, "time/tlim=2.0", "scalar_field/dump_dt=2.0",
                      "time/cfl_number=0.0625"]),
    ],
    # homogeneous coupled test fields in flat space (T10), level 1 (T11), stops (T12)
    "f": [
        ("bil", KG2, HOM + ["scalar_field/v_int=bilinear", "scalar_field/v_int_g12=4.0"]),
        ("biq", KG2, HOM + ["scalar_field/v_int=biquadratic", "scalar_field/v_int_g12=3.0"]),
        ("quad", KG2, HOM),
        ("tab", KG2, HOM + ["scalar_field/potential_2=table",
                            "scalar_field/table_file_2=@OUT@/f/table_m3.txt"]),
        ("lev0", DQ, [DQM, "time/tlim=1.0"]),
        ("lev1", DQ, [DQM, "time/tlim=1.0", "scalar_field/noise_level=1"]),
    ],
    # discriminating runs of journal entry 5: large spectator scales, the fourth run of
    # the even parts, the single-field release path with both signs
    "g": [
        ("sp100", SP, B_COMMON + [mf("mf_spectator_modes.txt"),
                                  "scalar_field/noise_mode_scale_2=100.0"]),
        ("sp200", SP, B_COMMON + [mf("mf_spectator_modes.txt"),
                                  "scalar_field/noise_mode_scale_2=200.0"]),
        ("hm", DQ, [DQM, "time/tlim=4.5", "scalar_field/noise_mode_scale=-0.5"]),
        ("sr_p", SR, SR36),
        ("sr_m", SR, SR36 + ["scalar_field/noise_mode_scale=-1.0"]),
    ],
    # third batch, with the final build: the tensor sector with the lattice mode
    # equation on the two-field background, and the stop of id = plane
    "h": [
        ("tlat", DQ, [DQM, "time/tlim=4.5", "scalar_field/noise_mode_scale=0.0",
                      "scalar_field/noise_tensor_mode_eq=lattice"] + TENS),
    ],
    # through the turn (journal entry 9)
    "m": [
        ("turn", DQ, [DQM, "time/tlim=13.0"]),
    ],
    # three mixed fields and four free fields in de Sitter space (T15)
    "n": [
        ("ds3", os.path.join(PROB, "mf_desitter3.athinput"),
         [mf("mf_desitter3_modes.txt"), "time/tlim=4.5"]),
        ("ds4", os.path.join(PROB, "mf_desitter4.athinput"),
         [mf("mf_desitter4_modes.txt"), "time/tlim=4.5", "scalar_field/dump_noise=true"]),
    ],
    # three rolling fields coupled through gravity, mode scales +1 and -1 (T16)
    "q3": [
        ("p", os.path.join(PROB, "mf_triple_quadratic.athinput"),
         [mf("mf_triple_quadratic_modes.txt"), "time/tlim=4.5"]),
        ("m", os.path.join(PROB, "mf_triple_quadratic.athinput"),
         [mf("mf_triple_quadratic_modes.txt"), "time/tlim=4.5",
          "scalar_field/noise_mode_scale=-1.0"]),
    ],
    # stop on a statically refined mesh (T17): the de Sitter deck with one refined region
    "s3": [
        ("smr", (DS, "\n<mesh_refinement>\nrefinement = static\n\n<refined_region1>\n"
                     "level = 1\nx1min = 1.0\nx1max = 3.0\nx2min = 1.0\nx2max = 3.0\n"
                     "x3min = 1.0\nx3max = 3.0\n"),
         [mf("mf_desitter_modes.txt"), "meshblock/nx1=16", "meshblock/nx2=16",
          "meshblock/nx3=16", "time/nlim=1"]),
    ],
    "s2": [
        ("plane", KG2, ["problem/id=plane", "problem/pi0=0.1", "time/nlim=1"]),
    ],
    "s": [
        ("bc", KG2, ["mesh/ix1_bc=outflow", "mesh/ox1_bc=outflow", "time/nlim=1"]),
        ("level2", DS, [mf("mf_desitter_modes.txt"), "scalar_field/noise_level=2",
                        "time/nlim=1"]),
        ("power", DS, [mf("mf_desitter_modes.txt"), "scalar_field/noise=power",
                       "time/nlim=1"]),
        ("plane", KG2, ["problem/id=plane", "problem/pi0=0.1", "time/nlim=1"]),
    ],
    "e": [
        ("full", (DQ, "\n<output1>\nfile_type  = rst\ndt         = 0.5\n"),
         [DQM, "time/tlim=1.0", "scalar_field/dump_dt=0.25", "scalar_field/hist_dcycle=1",
          "scalar_field/con_dcycle=1"] + TENS),
        ("tonly", DQ, [DQM, "time/tlim=4.5", "scalar_field/noise_mode_scale=0.0"] + TENS),
        ("tboth", DQ, [DQM, "time/tlim=4.5"] + TENS),
    ],
}


def run_case(exe, rundir, deck, args):
    os.makedirs(rundir, exist_ok=True)
    if isinstance(deck, tuple):
        base, text = deck
        deck = os.path.join(rundir, os.path.basename(base))
        with open(deck, "w") as fp:
            fp.write(open(base).read() + text)
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    flag = "-r" if deck.endswith(".rst") else "-i"
    with open(os.path.join(rundir, "athena.log"), "a") as log:
        proc = subprocess.run([exe, flag, deck] + list(args) + ["-d", rundir], cwd=rundir,
                              stdout=log, stderr=subprocess.STDOUT, env=env)
    return dict(dir=rundir, deck=deck, args=list(args), status=proc.returncode,
                wall=round(time.time() - t0, 1))


def main():
    out = sys.argv[1]
    argv = sys.argv[2:]
    exe, workers = EXE, 5
    if "--exe" in argv:
        i = argv.index("--exe")
        exe = argv[i+1]
        del argv[i:i+2]
    if "--workers" in argv:
        i = argv.index("--workers")
        workers = int(argv[i+1])
        del argv[i:i+2]
    jobs = []
    if "f" in argv:
        # table of V = 9 phi^2/2 for field 2 (the quadratic potential of mass 3)
        os.makedirs(os.path.join(out, "f"), exist_ok=True)
        with open(os.path.join(out, "f", "table_m3.txt"), "w") as fp:
            fp.write("# phi V dV/dphi of V = 9 phi^2/2\n")
            for i in range(401):
                x = -2.0 + 0.01*i
                fp.write(f"{x:.17e} {4.5*x*x:.17e} {9.0*x:.17e}\n")
    for g in argv:
        for case, deck, args in GROUPS[g]:
            jobs.append((exe, os.path.join(out, g, case), deck,
                         [a.replace("@OUT@", out) for a in args]))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        res = list(pool.map(lambda j: run_case(*j), jobs))
    # the continued run of the restart test: from the restart file at t = 0.5 of e/full
    if "e" in argv:
        full = os.path.join(out, "e", "full")
        rst = sorted(f for f in os.listdir(os.path.join(full, "rst"))
                     if f.endswith(".rst")) if os.path.isdir(os.path.join(full, "rst")) \
            else []
        cont = os.path.join(out, "e", "cont")
        if rst:
            # the file written at t = 0.5 is the second (number 00001)
            pick = [f for f in rst if ".00001." in f]
            src = os.path.join(full, "rst", pick[0] if pick else rst[0])
            os.makedirs(cont, exist_ok=True)
            res.append(run_case(exe, cont, src, ["time/tlim=1.0"]))
        else:
            res.append(dict(dir=cont, status=-1, note="no restart file in e/full"))
    with open(os.path.join(out, "runs_" + "".join(argv) + ".json"), "w") as fp:
        json.dump(dict(exe=exe, results=res), fp, indent=1)
    # the cases of group s are expected to stop with a message
    bad = [r for r in res if (r["status"] != 0) != (os.sep + "s" + os.sep in r["dir"]
                                                    or os.sep + "s2" + os.sep in r["dir"]
                                                    or os.sep + "s3" + os.sep in r["dir"])]
    for r in res:
        print(r["dir"], r["status"], r.get("wall"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
