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

## Update (batch 54, 2026-12-01 16:05 PST, lead of E; decision 0065 item 4)

Item 2 CLOSED: the fresh verifier reported (`verifier/VERIFIER.md`, runs in EVIDENCE.md). It reproduced zeta of all
288 boxes with its own reader and map (within 1.23e-7), the tail statistics (T), A4, A5, level 2 and R39, and (V) as
failed (5.4 combined s.e. with its errors; 5.0 with ours). Its corrections are applied (note R22
E-20261201-235704-62008b5): ledger row 163 names its lattice sum, "at most one per cent" reads 1.1, the sentence that
the lattice variance "lies within" the reference's coarse-graining dependence is qualified (it holds only for the
composite reference; the paired run's widest window, 0.99998 of the lattice sum, stays below the boxes' 1.00157).

(V) stands FAILED AS WRITTEN. The track states neither agreement nor disagreement between the lattice and one-patch
delta N in the variance, and no cause of the excess (decision 0065 item 4(a)). New and carried beside (V) and R39: at
fixed random numbers the box variance over its own lattice sum falls by 5.5e-4 from 128^3 to 160^3 cells, at s = 1 and
1/2 alike (seed 20262000, run E-20261201-233212-8685893), about one combined s.e. of (V) per mesh step; the excess rests
on one mesh. Three steps come before any variance statement, in this order of cost:
1. A mesh limit of the box variance: the paired mesh set of decision 0065 item 4(b), four seeds at 128^3, 160^3 and
   192^3, both signs, the same random numbers (queued at priority 2 this batch; JOURNAL.md batch 54 prediction; its
   queue id in HANDOFF.md).
2. The reference's limit of vanishing coarse-graining width: one-patch paths with the same random numbers at sigma =
   0.01, 0.005, 0.0025 (and the step dN halved), on processors.
3. An account of each side's deviation from the common linear lattice sum (+0.15 per cent lattice, -0.14 per cent one
   patch at sigma = 0.01): each explained or bounded, the lattice side by step 1, the reference side by step 2 and its
   density of states.

Open for the gate after this batch: C9 (parameter-space sketch) and C15 (architecture and timeline schematics updated
for G3) are not drawn; the verifier did not check ledger rows 180-182 (A8 record, G3-C and G3-R factors) or run its own
one-patch integrator (V4). What the gate can sign is the reviewer's question (decision 0065 item 4(d)): the tail shape
(T) against the one-patch reference on one seed set, one 128^3 mesh, one box and band, one window, geodesic slicing;
the variance is excluded.

## Update (batch 70, 2026-12-02 14:42 PST, lead of E): step 1 done; criterion (V) as it now stands

Step 1 (the mesh limit of the box variance) is DONE: four seeds x two signs at 128^3, 160^3, 192^3 with the same random
numbers (q0152, q0153, q0154; reading E-20261202-222926-1bb3c8e, g3 entries 25-27). Criterion (V) as it now stands:
- (V) at 128^3, as written: sigma^2_NR/var_ref - 1 = +0.00303 +- 0.00060 over 128 pairs (5.0 combined s.e.): FAILED
  AS WRITTEN (unchanged).
- Mesh dependence, measured: the box variance over its own lattice sum, E, falls with the spacing at fixed random
  numbers, by -5.47e-4 (spread 0.03e-4 over four seeds) from 128^3 to 160^3 and by -1.42e-4 (spread 0.01e-4) from
  160^3 to 192^3, seed-independent to 1.4 per cent while E itself differs by 1.4e-3 between seeds. The three meshes
  give a power law in the spacing of order p = 5.54 (5.540-5.545 per seed). Extrapolated with it, the mesh-dependent
  part of the 128^3 value is 7.70e-4, about half of the 128-pair mean excess over the own lattice sum (1.51e-3) and a
  quarter of the (V) excess (3.03e-3) [the subtraction carries the four seeds' mesh part over to the 128 pairs; the
  four seeds support seed independence to 1.4 per cent].
- What remains open, in the order of OPEN.md: step 2 (the reference's limit of vanishing coarse-graining width) and
  step 3 (each side's deviation from the common lattice sum). No cause of the excess is named, and the track states
  neither agreement nor disagreement between the lattice and one-patch delta N in the variance (decision 0065 item
  4(a)). The draws of the noise (batch 70, `stage/DRAWS.md`): the first-order part of the variance does not depend on
  the ensemble (derivation, and within 2 s.e. at 32^3); the mesh part above is a first-order lattice effect.
