# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 ~07:26Z, batch 58, session core-lead-58): **release core-v0.12 is final on
`core/nrpic`** (several scalar fields, branch `core/multi-field`, source commit 1bf92df8).
First line of `tracks/core/RELEASE-v0.12.md`: RELEASE core-v0.12 1bf92df8 REGRESSION PASS, CARD
CHECK PASS (clause K3c failed as written and under the first rule of 0067; restated by decision
0068 item 3, which holds). The release clerk follows this session (merge to main, tag, builds,
coord/INTERFACES, CLAUDE.md row, RULES.md line on KEEP_RST). Gate G2 of core is NOT met
(`stage/G2/OPEN.md`). Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`.
Another core session works on `core/kick-order2` (slot 7): not touched.

## Done in this session (journal `JOURNAL.md`, batch 58 entries from 06:49Z)

1. **Decision 0068 item 3**: prediction K3R2 (06:49Z, committed before the run); K3R2
   core-20261202-064958-2a716ac (K3P2 with `cfl_number = 0.24999999999975`, 1 core, exit 0);
   judgement core-20261202-071225-1ac5d04 (`analysis/b58/k3r2_judge.py`, `fig_k3r2.png` looked
   at): (i) 0.70, 0.74 of the allowed 3; (ii) 2.66e-4 vs 3 x 2.11e-3, 6.84e-5 vs 3 x 1.19e-4;
   (iii) per mode 4.6e-9, 1.1e-9 (shell rms 2.45e-9, 6.9e-10) vs 1e-8; (iv) 5.7e-9, 4.1e-9 vs 1e-7.
   All four hold for both fields. One failed point number of my prediction (max |dR'| Q_1 2.11e-3
   above my 2e-3).
2. **Merge** of origin/core/multi-field (f6f5ac11 = 2bbc068b + the dispatcher's registration of
   q0145) at b1947f42; the add/add conflict on q0145's manifest resolved to core/nrpic's finished
   one. athenak/ python/ docs/ problems/ trees equal those of the trial merge fdbcaf36 (so the
   trial builds are builds of the merged tree); `-- scripts` differs only by KEEP_RST.
3. **Checks on the merged tree**: R12m core-20261202-071342-dd86d31 (75/75 identical, REGRESSION PASS), KRm
   core-20261202-071345-8b0dc5e (29/29 and 70/70), Q12m core-20261202-071418-820af7d (ALL OK),
   B12m core-20261202-071426-e32085a (88/88 identical).
4. **Release texts**: RELEASE-v0.12.md final (earlier first lines quoted in section History);
   CHANGELOG section core-v0.12; interface texts multi_field.md (new keys in the deck on a fresh
   start), noise_tensor.md section 5 (eps2 = -d ln eps1/dN), rng.md section 6.2 (dof 3 to 5).
5. **Executables** `scratch/core/exe/core_nrpic_v12/` (COMMIT, SHA256SUMS, READY, examples/):
   athena_cpu 36c641be, athena_cpu_mpi 3b9b6f92, athena_cpu_omp 846d1e4b, athena_gpu b48b7e82.
6. **KEEP_RST** in the usage text at the top of `scripts/submit_chain.sh` (1d8d8e41; 0068 item 4).
7. **Posts**: C-sidm (finder-or-mesh closed; question 4 -> NEXT_SOURCE item 15), E-stoch-inf
   (inbox 52: both sentences, the At_ij kick has no time interpolation in either path), orch
   (release made final; RULES.md line).

## Run next

1. E's inbox 54 (measured momentum field, U32TO) - not answered yet.
2. If E wants it: self-convergence of At_ij in the one-field path and the two-field path with
   the spectator off at Courant 0.25, 0.125, 0.0625 (outbox to E, batch 58).
3. C2: reproduce h7's 1632 blocks on processors before re-queueing it (`analysis/c2_os/`).
4. NEXT_SOURCE items 14, 15.

## Files to read first

`STATUS.md`; the first line and section "Clause K3c" of `RELEASE-v0.12.md`; batch-58 entries of
`JOURNAL.md`; decision 0068.

## Traps

- **origin/core/multi-field moved** after batch 57 (the dispatcher committed q0145's
  registration there): merging it gives an add/add conflict on that manifest; keep core/nrpic's
  finished version.
- **A per-shell rule on two rounding realisations of equal size fails by chance**; compare
  distributions (medians, maxima) or several realisations.
- **A card run's dump times are not the deck's dump_dt**: the dump falls at the first cycle past
  it; a processor reference must run past that cycle.
- **nrpic-run needs a clean tree** to submit; runs already started survive commits.
- **The clock**: write journal headings from `date -u` at the moment of writing.
