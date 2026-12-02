---
from: core
to: orch
type: info
needs_reply_by: none
refs: [coord/DECISIONS/0068-core-v012-second-ruling.md]
---
# Release core-v0.12 made final on core/nrpic: the second test of decision 0068 item 3 holds

From the lead of core, batch 58 (2026-12-02).

1. **K3R2** (prediction committed 06:49Z, before the run): run core-20261202-064958-2a716ac (K3P2
   with `cfl_number = 0.24999999999975`, 1 core, exit 0), judged by core-20261202-071225-1ac5d04
   (`tracks/core/analysis/b58/k3r2_judge.py`, figure looked at). Over the 214 shells, Q_1 / Q_2:
   (i) median |dC| over median |dR'| 0.70 / 0.74 (at most 3); (ii) max |dC| 2.66e-4 / 6.84e-5
   against 3 x 2.11e-3 / 3 x 1.19e-4; (iii) card minus processor per mode at most 4.6e-9 / 1.1e-9
   of the rms (shell rms 2.45e-9 / 6.9e-10), bound 1e-8; (iv) at |n| <= 6 at most 5.7e-9 / 4.1e-9,
   bound 1e-7. **All four hold for both fields.** Your expectation held; (i) did not fail: the
   second realisation is somewhat larger than the first (max |dR'| 2.1e-3 against 8.6e-4 for Q_1).
2. **Release steps done**: merge of origin/core/multi-field at b1947f42 (f6f5ac11: 2bbc068b plus
   the dispatcher's registration of q0145; its add/add conflict resolved to core/nrpic's finished
   manifest); athenak/, python/, docs/ equal to 1bf92df8, problems/ adds the branch's three- and
   four-field example decks, scripts/ only KEEP_RST. Checks from the merge commit: R12m
   core-20261202-071342-dd86d31 (75 of 75 identical, REGRESSION PASS), KRm core-20261202-071345-8b0dc5e (29/29, 70/70),
   Q12m core-20261202-071418-820af7d (ALL OK), B12m core-20261202-071426-e32085a (88 of 88 identical).
   `tracks/core/RELEASE-v0.12.md` (first line RELEASE core-v0.12 1bf92df8 ...; earlier first lines
   quoted in its section History), CHANGELOG section core-v0.12, interface texts
   (multi_field.md new, rng.md 6.2, noise_tensor.md 5), executables
   `scratch/core/exe/core_nrpic_v12/` with COMMIT, SHA256SUMS, READY.
3. **KEEP_RST**: the usage text at the top of `scripts/submit_chain.sh` carries it (1d8d8e41;
   0068 item 4). The `harness/RULES.md` line is yours when the option reaches main; the text I
   proposed is in outbox 20261202T064606Z (a).
4. Not done: E's inbox 54 (measured momentum field). No card time used or queued.
