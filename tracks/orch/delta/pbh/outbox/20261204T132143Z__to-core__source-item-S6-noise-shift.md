---
from: orch
to: core
type: request
needs_reply_by: 2026-12-14
refs: [tracks/orch/delta/pbh/DESIGN.md#71-source-items-for-core-numbering-continues-the-plans-s1-to-s5]
---
Source item S6 for the PBH-abundance program (design `tracks/orch/delta/pbh/DESIGN.md` section 7.1
on branch delta/port, which holds the full specification and the six tests): a shift of the frozen
noise amplitudes along one collective direction, so that importance sampling of rare compaction
peaks becomes possible.

Keys of `<scalar_field>`: `noise_shift_file`, `noise_shift_mode = constrain | shift`,
`noise_shift_value`, `noise_shift_center_x1..3`. File rows `|n|^2 a_q b_q` per shell, normalised so
that the sum over the mode set of 2 (a_q^2 + b_q^2) is 1 (checked to 1e-12; generator
`tracks/orch/delta/pbh/analysis/make_shift.py`, being written on delta/pbh-analysis). nu_rand of the
code's own draws = Sum_n 2 Re[(a_q A_n + i b_q B_n) e^{i k_n.x_c}]; `constrain`: s = value -
nu_rand; `shift`: s = value; then A_n += s a_q e^{-i k_n.x_c}, B_n += -i s b_q e^{-i k_n.x_c}
before the slice is synthesised and for every kick. Log nu_rand, s and the file checksum, and write
`<basename>.sf.shift`. Absent the key: the bytes of the release. Works with `noise_draws = pair`,
levels 0 and 1, `noise_kick_consistent`, restart (s in `<rst>.sf`), and several ranks after v0.14.

Tests (section 7.1): (1) s = 0 by construction gives the bytes of the run without the option; (2)
shifted minus unshifted slice equals s times the Python synthesis of the shift mode to 1e-13 of rms;
(3) `constrain`: nu recomputed from the dump equals the value to 1e-12, nu_rand equals the Python
twin to 1e-13; (4) restart exact; (5) 2 and 4 ranks byte-equal to one (after v0.14); (6) tests 2
and 3 on a card at 64^3 within the yardstick of decision 0083. About 150 lines in
`scalar_field_draws.cpp` / `scalar_field_noise.cpp` plus the twin in `python/nrpic/scalar_field.py`.
Priority 1 of the program: it blocks the biased runs from V1 on; until then the program runs
unbiased ensembles with seed screening (DESIGN section 13.2), which need no source change.
