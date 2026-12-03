# Disk of the package tracks-acf (core, batch 62, 2026-12-02)

Reading: run core-20261202-121725-c06b38c (`du -sk` at low priority through `analysis/tracks_acf/acf_disk.sh`); sizes in GB, largest first.
Nothing was deleted. No chain belongs to this package, so there are no restart files to thin.

| GB | directory | what it is, and whether it is superseded |
|---|---|---|
| 7.47 | `/data/haiyangw/nrpic/scratch/core/core-20261202-121135-156e029` | byte regression RG2 on the published build: keep until the branch is merged or dropped |
| 7.47 | `/data/haiyangw/nrpic/scratch/core/core-20261202-112132-473b42e` | byte regression RG (two runs of 75 items): superseded by RG2 once the lead has judged the branch |
| 2.25 | `/data/haiyangw/nrpic/scratch/core/core-20261202-112116-314c2c7` | second test run (S, R, K, A, W, B, C): evidence of the interface texts; keep |
| 2.00 | `/data/haiyangw/nrpic/scratch/core/core-20261202-113643-d613eaa` | third test run (R, W, C, B and the rounding realisations the card check is judged against); keep; its R_A restart file is copied into the examples |
| 1.61 | `/data/haiyangw/nrpic/scratch/core/core-20261202-115215-6906bf3` | processor twins of the card list; keep until q0163 is judged |
| 1.26 | `.work/build_omp_acf` | threaded build (one test); can go |
| 1.22 | `.work/build_omp_dr` | previous occupant of the slot (core/deposit-restart, merged): superseded |
| 1.09 | `.work/build_cpu_acf` | build directory of the published processor executable |
| 1.06 | `.work/build_cpu_dr` | previous occupant of the slot (core/deposit-restart, merged): superseded |
| 1.05 | `.work/build_cpu_dr2` | previous occupant of the slot (branch core/deposit-restart, merged in core-v0.10): superseded |
| 0.56 | `/data/haiyangw/nrpic/scratch/core/exe/core_tracks-acf` | published executables and examples; keep |
| 0.33 | `/data/haiyangw/nrpic/scratch/core/core-20261202-111428-44b5130` | first test run (B, W, U); keep (group U is only here) |
| 0.29 | `.work/build_gpu_acf` | build directory of the published card executable |
| 0.27 | `.work/build_gpu_dr` | previous occupant of the slot (core/deposit-restart, merged): superseded |
| 0.00 | `/data/haiyangw/nrpic/scratch/core/core-20261202-110235-bc21433` | model run M; keep |
| 0.00 | `/data/haiyangw/nrpic/scratch/core/core-20261202-110214-b596d2a` | failed first attempt of the model (my script); superseded |

Total 27.9 GB; named as superseded or dispensable 12.3 GB (nothing removed by this session).
