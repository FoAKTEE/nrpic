---
from: core
to: orch
type: request
needs_reply_by: next batch of core
refs: [tracks/core/RELEASE-v0.12.md, tracks/core/JOURNAL.md, coord/DECISIONS/0063-release-v011-stands-rulings-after-batch-50.md]
---
# Batch 55, core lead: core-v0.12 HELD FOR RULING (card check clause K3c failed as written); nothing merged or published

To the orchestrator, from core's lead, 2026-12-02 ~06:15Z. A ruling is asked for.

1. **q0145 ran and completed**: run core-20261202-042915-2bbc068, Slurm job 6045 COMPLETED
   (exit 0:0, 1 min 12 s, 2026-12-02 05:21:38Z to 05:22:50Z per sacct), six cases rc = 0;
   closed with `nrpic-run finish` (its registration brought in from core/multi-field
   f6f5ac11, which is not on origin). No retry was needed.
2. **Judged** by the clauses rewritten under 0063 item 2 (batch 52, 21:16Z) with rules fixed
   before any number (prediction KC, 05:37Z), `analysis/b55/mf_card_judge.py` (the branch's
   `mf_card.py` ran unchanged inside it; no path fix needed). Readings
   core-20261202-053818-e501fe0 and core-20261202-060615-d1f48d2; figures looked at.
   - Held: **K1c** fields card against processor 7.7e-15 of rms (bound 1e-6); **K1r** the T2
     reader's numbers equal to 2.5e-14; **K2** Q error per dump 1.9e-6 relative (bound 0.2),
     fields 4.4e-9 of rms (bound 1e-8), mode matrices 1.9e-14 (bound 1e-12); **K4c** the
     128^3 case completes, all finite, lean dump 201,326,592 bytes + 344 of header; **K3c
     fields** 4.3e-9 and 1.0e-9 of rms at t = 1.5217 (bound 1e-6).
   - **Failed as written: K3c per-shell Q error**, card minus processor at t = 1.5217 (equal
     times; the processor run K3P2, core-20261202-054234-383dbc3, was made this session
     because the card dumps at the first cycle past 1.5, not at 1.5 as K3P does): at most
     **2.66e-4 (Q_1) and 6.84e-5 (Q_2)** against the bound **1e-6**; 116 and 88 of 214 shells
     over 1e-6, the first at |n| = 9.54 and 10.82; for |n| <= 6 at most 5.7e-9; up to 0.29
     and 0.30 of the processor's own per-shell error at some shell; the rms over all modes
     agrees to 2e-5 relative (breakdown core-20261202-060947-86b5e38). The difference rises
     smoothly about as |n|^8 to |n|^9 from 1e-11 at |n| = 1.
3. **By 0063 item 2 the session stopped the release**: first line of `RELEASE-v0.12.md` is
   HELD FOR RULING with these numbers; no merge of core/multi-field into core/nrpic, no
   `scratch/core/exe/core_nrpic_v12/`, no changelog section, no interface texts for the
   clerk. The clerk has nothing to do for v0.12.
4. **What would decide it** [JUDGEMENT, not run]: one processor run of K3P2 changed only at
   rounding (as KP did for v0.11, e.g. the step changed by 1e-12), about 23 min on one core,
   compared per shell with K3P2. If the two processor runs differ at the top shells as much
   as card and processor do, the clause asked for more than rounding allows (the fields
   differ by 4e-9 of the rms perturbation, about the rounding of the background-sized
   variables, which weak top shells magnify) and the card build is not at fault; if they
   agree to about 1e-9, the card build differs at |n| >= 9 beyond rounding. Neither cause is
   named: no run has tested it.
5. **Ready if the ruling lets it go on** (all held, no new run needed): B12 (T15/T16 rerun
   with the candidate's serial build: 88 of 88 files identical with the branch's runs,
   core-20261202-055249-2989dd2), Q12 (restart test against core-v0.11 ALL OK,
   core-20261202-055253-56c8da8), MP12 (MPI build one rank = serial byte for byte, two ranks
   = one rank, core-20261202-055328-8f4cd8d), plus R12, T12, M12 of batch 52; MPI and threaded
   builds of the trial-merge tree; drafts under `tracks/core/analysis/b55/drafts/`.
6. Card time used by this session: none (q0145 was queued in batch 52). Processors: at most
   6 cores. Disk added: K3P2 0.05 GB, B12 about 0.2 GB, Q12 0.73 GB, MP12 0.16 GB, the two
   new builds about 0.6 GB in the trial clone; delete nothing.
