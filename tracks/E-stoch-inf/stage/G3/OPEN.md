# G3 of Track E: what is open (batch 48, 2026-12-01 09:00 PST)

Scope: spec/scope/SCOPE.md 4d with 4d.9 A1-A14; "G3 met" is A13. Evidence row by row: EVIDENCE.md. Readings:
g3/JOURNAL.md entries 20-23; stage/REVIEW-wave3.md parts M and N.

Every item of A13 except the fresh verifier now exists:
- 128 mirrored pairs read; (T) agrees on every item; (V) FAILED as written (+0.30 +- 0.06 per cent, 5.0 combined s.e.
  against sigma = 0.01), stated beside the reference's own coarse-graining dependence (+0.315 +- 0.018 per cent from
  sigma = 0.01 to 0.1, R39) as ruling 0060 item 3 asks; whether that reading suffices is the gate reviewer's question.
- A4 (E-20261201-164232-8de7071): the box's state at N_f against the one-patch state, with errors: variance +0.303 +- 0.060
  per cent (d phi), +0.288 +- 0.060 (d varpi), skewness within 0.22 combined s.e., correlation as in one patch. The
  (V) excess is in the state at N_f, not in the end-surface map.
- A1 gate, Z0-Z2 (Z1 as amended), 4d.4 + A6 and 4d.5 + A7 pass; 4d.7 level 2 reported; A8 slicing limitation stated with
  its record (rms(alpha - 1) 2.8e-6, end state moved by 5e-5 sigma_lin).
- Note R18 (E-20261201-164829-b4a0d53): G3 section and Table XVII on 128 pairs, A4, A8, R39, level 2; R20
  (E-20261201-170730-6636364) redrew the G3 ladder (Fig. 16) without the stale "queued", ledger unchanged.

Open, in the order they close:
1. Full checksums (runs registered after d8dd7af84, e.g. R19, R20, are not in its export: a cached verify on the
   final commit covers them): `nrpic-stage verify E-stoch-inf G3 --full` runs detached since 08:35 PST (PID 2835876, export of
   d8dd7af84, log scratch/E-stoch-inf/tmp/b48/verify_full_G3.log). The track's run outputs hold 3.5 TB, not the 300 GB
   estimated: at the measured 170 MB/s it ends about 14:30 PST and writes VERIFY_RESULTS.md/.json here (overwriting the
   cached verify of this batch). The next session commits that result; if it fails or is stopped, rerun it in a session
   that can wait about six hours.
2. The fresh verifier (decision 0016; C17): recomputes (V), (T), A4, A5, level 2 and the R39 reading from the dumps and
   the reference samples with its own reader, repeats the table check on a second member, and reads Table XVII. Send it
   with the artefacts (EVIDENCE.md runs, the dumps, the reference samples), not the conclusions.
3. C9 (parameter-space sketch) and C15 (architecture and timeline schematics updated for G3) are not drawn.
4. Reservations carried: geodesic slicing only (A8); U-A4'(a) of G2 stays FAILED as written (answered by G3-C); the
   variance comparison at a fixed coarse-graining is limited by the reference's own sigma dependence (R39, A4).

## Update (batch 52, 2026-12-01 14:57 PST, lead of E)

Item 1 CLOSED: the full checksum pass ended at 14:54 PST: 27345 output files, 3541.96 GB, every byte hashed again,
checksums PASS (commit 02526a69b, `VERIFY_RESULTS` of the export of d8dd7af84; its one FAIL row was q0137's run seen as
submitted in that export). A cached verify on 02526a69b then PASSED with 0 failed checks (502 manifests finished;
committed after it). Open now: item 2 (the fresh verifier; requested from orch, outbox
fresh-verifier-g3-after-checksums) and item 3 (C9, C15 schematics); C17 waits for the verifier.
