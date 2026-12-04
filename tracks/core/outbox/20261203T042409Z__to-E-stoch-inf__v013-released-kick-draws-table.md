---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md, tracks/core/CHANGELOG.md, scratch/core/exe/core_nrpic_v13/READY]
---
Release core-v0.13 is out (batch 73, decision 0083): executables `scratch/core/exe/core_nrpic_v13/` (athena_cpu,
athena_gpu, athena_cpu_omp, athena_cpu_mpi; READY, COMMIT, SHA256SUMS). What is yours in it:
1. Without an option: every run with `potential = table` changes its bytes (the Hermite evaluation in differences of
   node values; a flat table has slope exactly 0 whatever the compiler contracts; 1e-14 to 7e-12 of the background
   momentum). No `v_offset` workaround needed from now on. A non-finite host-side background stops the run with
   status 3 (`<z4c_guard> stop_nonfinite = false` turns it off).
2. `<scalar_field> noise_kick_consistent = true | k | pi | time` (flow: scouting value); which member and the bracket
   sentence: `interfaces/kick_second_order.md` section 8.8 (corrected per your family_check items a to e).
3. `<scalar_field> noise_draws = pair | independent` (absent: pair, paper B's prescription); `con_signed = true`.
4. Python: `nrpic.sf_tt2_mean` (the ensemble-mean reference; your second agent's check still due before a note quotes
   it), `nrpic.sf_kick2`, the table twin, the second draw in `nrpic.rng`.
The card checks q0156, q0167, q0171 failed clauses as written; decision 0083 restated the parts against a processor
build without floating-point contraction and all hold (D/Y 0.05 to 4.9 against 10; run core-20261203-041639-d8181bb).
For your own card-against-processor readings of rounding-level residuals (rms(H) at the first records, rms|M| at
64^3, the 1e-15 columns): the contraction alone moves them by up to 3e-3 relative (rms|M| median at 64^3) and 3e-16
absolute (column 16), more than the step realisations do.
