# Phase B: collapse benchmarks in amplitude

Roadmap section 09, items B1 to B5: reproduce known spherical thresholds, quoted in amplitude, with the
program's 3D code (AthenaK, Z4c, the radiation fluid of C1) before realistic peaks are collapsed. The
working record with every prediction and outcome is `JOURNAL.md`; this file says what the tools do.

## 1. The benchmarks

| Name | Profile the generator takes | Threshold of the source | Start of the source, used here |
|---|---|---|---|
| G | zeta = mu exp(-r^2/r_m^2), r conformally flat | mu_c = 0.79579 +- 1e-5 (2512.21151, 1D); 0.79578 to 0.79585 (2608.13206, 3D, two resolutions) | eps = 1/(a_i H_i r_m) = 0.1 (1D; the 3D runs 0.0816) |
| Q1 | Escriva's q = 1: K(rbar) proportional to exp(-rbar^2/rbar_m^2) in the areal coordinate, mapped to zeta(r) by `collapse/qfamily.py` | delta_c = C(r_m) = 0.49774 +- 2e-5 (1907.13065), O(1e-3) floor from eps | eps = 0.1 in the areal rbar_m, i.e. H_i = e^{-zeta(r_m)}/(0.1 r_m) |

Our compaction C = f [1 - (1 + r zeta')^2] = f K rbar^2 is Escriva's (and Musco's) 2 dM/R on comoving slices,
so delta_m needs no conversion (JOURNAL entry 1.2, with the check). Thresholds are quoted in the amplitude
(mu for G; delta_m with C_l(r_m) and zeta(0) for Q1). Masses (B5, not yet) convert Ning et al.'s horizon mass
(aH r_m = 1) to ours (aH r_m e^{zeta(r_m)} = 1) by e^{2 zeta(r_m)} = 1.80 at mu_c.

## 2. Data, deck, executable

- `scripts/make_bench_data.py OUT --profile G|Q1 --amp A --n N`: NRCOSMO2 file on an N^3 mesh over
  [-46, 46)^3 (r_m = 10), peak at the origin (a cell corner), images summed; `radiation_id(order="full")`;
  prints the `hubble` the deck must get. G uses 64^3 files (zeta-tilde ~ e^{-k^2 r_m^2/4}: exact on the root
  mesh); Q1 uses 256^3 files (its zeta has an exponential Fourier tail, JOURNAL entry 1.2).
- `decks/bench_m16.athinput` (mesh M16): root 64^3 with MeshBlocks of 16^3 and static levels to r_m/111;
  288 MeshBlocks, 1.18e6 cells; cfl 0.2 (H dt <= 0.018); slices of the Z4c variables on the three axes every
  0.5; restart files only at the end of a segment. Planned for the resolution study (not run): M20 and M24,
  the same level boundaries with root 80^3 / 96^3 and MeshBlocks of 20^3 / 24^3.
- `decks/bench_test_cpu.athinput`: a 32^3 deck for plumbing tests only.
- Executables: `scratch/orch/bench/bin/athena_gpu_a100` (card) and `athena_cpu` (serial processors), copies of
  the C1 builds whose source equals delta/port's `athenak/` (PROVENANCE.txt, SHA256SUMS there).

## 3. The decision (`scripts/decide.py`)

COLLAPSE: a trapped coordinate sphere on the axes (Theta+ < 0 and Theta- < 0 at two or more neighbouring
cells of a half-axis, in two consecutive slices). DISPERSAL: nothing trapped, the lapse ratio
alpha-min/alpha-max past its minimum and above 0.9, and rho-max/rho-mean past its maximum and falling over the
last 2 time units. Otherwise UNDECIDED; a run undecided at t = 100 is extended once to 140, then reported
and not used to narrow a bracket. The apparent-horizon finder is not used (it runs for information,
started at 1.2 r_m). `python3 decide.py RUNDIR[,RUNDIR...] --tlim T --json OUT`.

## 4. The bisection on the card queue

- State: `scratch/orch/bench/state/<bench>/state.json` (configuration and every run), handled under a lock
  by `scripts/bench_state.py` (`init`, `assign`, `record`, `beat`, `status`). The bracket is
  [largest amplitude that dispersed, smallest that collapsed]; new amplitudes are the configured initial
  ones, then steps outward while an end is missing, then midpoints of the widest gap among the bracket ends
  and the runs in flight, until the bracket is at its target or `max_runs` are spent. A non-monotone result
  stops the bench.
- A card task (`scripts/worker.sh`, enqueued by `scripts/enqueue_bench.sh enqueue <bench> <n>`, names
  `11-bench-<step>-wNN-<bench>`, walltime header 1500 s) registers one session (`harness/bin/nrpic-run`,
  scouting, G0) only if the state has work for it. The session (`scripts/session.sh`) runs one segment
  after another (`scripts/bench_run.sh`, in `<run dir>/<label>.s<segment>`) while the lane has at least 20
  minutes left.
- A segment makes the data on the first segment, starts AthenaK (or continues from the chain's restart
  file), applies `decide.py` every 30 s and stops AthenaK as soon as the run is decided, extends an
  undecided run once, and records the outcome. A segment cut by the lane (SIGTERM: the queue requeues the
  task as `.rN`, which resumes its run; or the wall limit: any worker takes the run over once its task is
  gone and it has had no sign of life for 30 minutes) continues from its restart file. Chains:
  `scratch/orch/bench/chains/<bench>/<label>/` (data file, restart files, segments.txt, final.json).
- Inspect: `scripts/enqueue_bench.sh status <bench>`. Stop a bench: remove its pending tasks from
  `scratch/orch/queue/pending/` (only `11-bench-*`); the state keeps every result.

| Bench | Profile, mesh, file | Target | Initial amplitudes | max_runs |
|---|---|---|---|---|
| G16 | G, M16, 64^3 | 1e-3 in mu | 0.795, 0.775, 0.815 (then steps of 0.02) | 14 |
| Q16 | Q1, M16, 256^3 | 1e-3 in delta_m | 0.4975, 0.4775, 0.5175 (then steps of 0.02) | 14 |

## 5. Cost

F6 (the M16 mesh) ran at 5.8e6 cell updates per second on one A100: 0.20 s per step. A run of M16 to t = 100
at dt = 0.018 is 5560 steps, 19 minutes (26 to 140); a decided run stops earlier. With the session's
registration (about 2 minutes) and the data (seconds for 64^3, about 2 minutes for 256^3): 0.25 to 0.45
card-hours per run, 3 to 6 card-hours per bench to 1e-3. Device memory: 11 GiB, 13 with a 256^3 file.

## 6. Tests

`scripts/test_decide_f6.py` (the rule on the F6 runs), `scripts/test_start.sh` (two steps of the deck on
processors, initial residual per level), `scripts/test_plumbing.sh` (the run, session and state scripts on
the 32^3 deck with forced decisions). `scripts/test_worker.sh` (a card task's path: worker.sh registering a session through nrpic-run). Outcomes in JOURNAL entries 3, 4 and 7.
