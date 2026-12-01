# future/round2: Round B of the future-work programme on release core-v0.11 (tensor science)

Lead of E, batch 52 (2026-12-01). Plan: `../PLAN.md` sections 6 and 7 (Round B as amended). Predictions before every
run: `JOURNAL.md` entries 1-3. Card executable: `scratch/core/exe/core_nrpic_v11/athena_gpu` (the release's
card-checked build); processor smoke tests on `.work/build_cpu_v11/src/athena`.

| Queue | Label | List | What | Card-h expected (requested) | Disk |
|---|---|---|---|---|---|
| q0150 | E-t128-mech | inputs/t128_mech.list | inflection deck, both sectors, 128^3: s = 1, -1, 1/2, tensor only, scalar only; criterion A10 (tensor/spec/TESTS.md) | 0.19 (0.5) | 10 GB |
| q0151 | E-fs128-r1 | inputs/fs128.list | F6 (no kicks, slice at 3/4 k_Nyq) at A = 1, 1000 and F10 (kicks at crossing) at A = 1, 1000 and scale 1, on the set-up of arXiv:2412.19731 | 0.5 (0.9) | 11 GB |

Files: `inputs/fs128_tensor.athinput` (the published set-up in code units; nmax2 3969), mode files
`inputs/modes_fs_n4096.txt`, `inputs/modes_tensor_fs_n4096.txt` and `inputs/fs_setup.json` (run
E-20261201-222015-dac98ab); scripts `scripts/make_fs.py` (set-up), `scripts/fs_scales.py` (slice amplitude and the
scales for sigma_h = A x 1e-5, run E-20261201-223300-a81991d), `scripts/mech.py` (A10 reader, tested on q0137,
E-20261201-223848-f41c80b); `smoke.sh` (S1 E-20261201-223333-fa3824a partly refuted, S1b E-20261201-223405-1eadbed
held).

Open: the published normalisation of sigma_h (RISKS R54, [TO VERIFY]); readers for q0151 (shell powers from
`fs.sf.tens.hst`, h_+ skewness from dumps); the F10 ladder's next scales and F6's 8 seeds after q0151 is read.
