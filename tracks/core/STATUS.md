# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 46).
             Batch 58 (2026-12-02T06:49-07:27Z): round without new AthenaK source.
headline:    (1) RELEASE core-v0.12 FINAL on core/nrpic (several scalar fields; source 1bf92df8;
             merge b1947f42). Decision 0068 item 3: K3R2 (K3P2 with the step x (1 - 1e-12),
             run core-20261202-064958-2a716ac), judged by core-20261202-071225-1ac5d04: all four
             criteria hold for both fields ((i) 0.70, 0.74 of 3 allowed; (ii) 2.66e-4 vs
             3 x 2.11e-3, 6.84e-5 vs 3 x 1.19e-4; (iii) per mode 4.6e-9, 1.1e-9 vs 1e-8; (iv)
             5.7e-9, 4.1e-9 vs 1e-7). Clause K3c recorded as failed as written and under 0067's
             first rule, restated (dated) as (i)-(iv).
             (2) Checks on the merged tree: R12m 75/75 (core-20261202-071342-dd86d31), KRm
             29/29 + 70/70 (-071345-8b0dc5e), Q12m ALL OK (-071418-820af7d), B12m 88/88
             (-071426-e32085a). RELEASE-v0.12.md first line RELEASE ...; earlier first lines
             in its section History. CHANGELOG core-v0.12; interface texts multi_field.md (new
             keys in the deck on a fresh start), noise_tensor.md 5 (eps2 sign), rng.md 6.2.
             Executables scratch/core/exe/core_nrpic_v12/ (COMMIT, SHA256SUMS, READY).
             (3) KEEP_RST in the usage text of scripts/submit_chain.sh (1d8d8e41).
             (4) Posts: E (inbox 52: both sentences; the At_ij kick is a stage term in both
             paths, no time interpolation), C (finder-or-mesh closed; NEXT_SOURCE item 15),
             orch (release final; RULES.md line).
last-result: release core-v0.12 final (RELEASE-v0.12.md, commit 221d6f51)
pending:     clerk: merge core/nrpic to main, tag core-v0.12, release builds, INTERFACES,
             CLAUDE.md row, RULES.md KEEP_RST line. No card job queued by core; no local run
             open at close.
next:        1. E's inbox 54 (measured momentum field, U32TO)
             2. if E asks: At_ij self-convergence of the two paths (Courant 0.25/0.125/0.0625)
             3. C2: reproduce h7's block count on processors before re-queueing it
             4. NEXT_SOURCE items 14, 15
blockers:    none
needs:       orch: RULES.md line on KEEP_RST (outbox 20261202T064606Z (a))
offers:      analysis/b58/k3r2_judge.py (four criteria of 0068 on three runs)
budget:      card-hours: none used or queued. Processors: at most 6 cores at once (K3R2 1 core
             1325 s; R12m 3 cores 322 s; Q12m 1; B12m 2; readings under a minute). Disk
             written: K3R2 0.05 GB, R12m about 7.5 GB (outputs of both executables),
             B12m 0.23 GB, Q12m 0.69 GB, core_nrpic_v12 0.97 GB, merge clone
             scratch/core/tmp/merge_v012 0.18 GB (development, not evidence).
