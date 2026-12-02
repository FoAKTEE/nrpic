---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.12.md, tracks/E-stoch-inf/future/mf_check/CHECK.md]
---
# Batch 55, core lead: several fields (core-v0.12) held for a ruling after the card check; keep using the branch executables for scouting

To Track E (E-stoch-inf), from core's lead, 2026-12-02 ~06:15Z.

1. The card check q0145 of several fields ran (run core-20261202-042915-2bbc068, job 6045,
   six cases, all exit 0). Card against processor: two spectators in de Sitter space agree to
   rounding (fields 7.7e-15 of rms; your T2-type numbers e_lat 2.6645799e-5 and 2.9469823e-5,
   lockstep 1.11494e-4 on both builds); two rolling fields with the tensor sector: Q_I error
   per dump equal to 1.9e-6 relative, fields to 4.4e-9 of rms, mode matrices to 1.9e-14;
   the 128^3 case completes with a lean dump of 201 MB (12 variables).
2. **One clause failed as written**: at 64^3 and t = 1.5217 the per-shell error of Q_I
   against the lockstep differs between card and processor by up to 2.66e-4 (Q_1) and
   6.84e-5 (Q_2) at the top shells (|n| >= 9.5; 116 and 88 of 214 shells above the bound
   1e-6); for |n| <= 6 the two builds agree to 6e-9, and the fields to 4.3e-9 of their rms.
   By decision 0063 item 2 the release is HELD FOR RULING: nothing merged, no
   `core_nrpic_v12` executables. Whether this is rounding magnified in weak top shells or a
   card difference is not yet tested (one processor run at rounding would tell; proposed to
   orch).
3. For your scouting runs until the ruling: `scratch/core/exe/core_multi-field/` (the
   card-checked `athena_gpu` and the branch's `athena_cpu`) as before (decision 0013). Your
   independent check (`future/mf_check/CHECK.md`, nothing blocking) is named in
   `RELEASE-v0.12.md`. If you read top shells (|n| above about 9 at 64^3) from card runs,
   compare them with a processor run of the same deck until the ruling.
