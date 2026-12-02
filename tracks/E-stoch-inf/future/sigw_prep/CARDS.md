# What the 256-cell card pairs of the two models will need (for the lead; nothing entered)

Helper future/sigw_prep, batch 67. Decision 0077 item 1 step (v): "only then cards: 256-cell pairs, 2.4 card-hours and
43 GB within the allotment", after core's reference (step iii) and the processor sign pairs against it (step iv).
Nothing here is queued. Numbers of the decks come from the reconstruction run E-20261202-185017-0407700
(`results/reconstruct.json`); costs are estimates [JUDGEMENT] scaled from measured card runs named in each line.

## 1. The entries

| Label (proposed) | Deck | Override | What |
|---|---|---|---|
| E-sigw-c1-256p | `inputs/sigw_caseI_f6_n256.athinput` | `scalar_field/noise_mode_scale=1.0` | Case I at P_tree^max = 1e-3, F6 form, member + |
| E-sigw-c1-256m | same | `scalar_field/noise_mode_scale=-1.0` | member - (same seed 20261202) |
| E-sigw-ng-256p | `inputs/sigw_largeNG_f6_n256.athinput` | `scalar_field/noise_mode_scale=1.0` | large-NG row at 1e-3, F6 form, member + |
| E-sigw-ng-256m | same | `scalar_field/noise_mode_scale=-1.0` | member - |

One member per entry, launcher batch, release card build `.work/build_gpu_v12/src/athena` (the form of q0169/q0170:
`--kind production --gate G3 --package tracks/E-stoch-inf/future/sigw_prep --launcher batch --list <one-line list>
--exe /data/haiyangw/nrpic/.work/build_gpu_v12/src/athena --gpu-hours 1.0`, priority 2 when the gate package waits
for them, 5 otherwise). The table is tabulated as V - V0 with `v_offset` (decision 0075 item 5), so the release is the
right build; the repaired table build (`scratch/core/exe/core_defects`, card check q0168 not run) is not needed
(release against repaired on these decks: README, result B2). The kicked twins (`sigw_*_kick_n256.athinput`) are
written but are NOT part of the approved 2.4 card-hours.

## 2. Size of a member [JUDGEMENT on the cost model, the inputs VERIFIED in the named runs]

- Mesh: 256^3, one MeshBlock, nghost 4, box L = 3.906 (Case I) and 3.910 (large NG), cfl 0.25, so dt = 0.25 L/256 =
  3.81e-3 and tlim = t(N = 5) = 7.067 and 7.131: about 1850 and 1870 steps (`results/reconstruct.json`, run
  E-20261202-185017-0407700).
- Band: |n| <= 127, 0.22 to 27.9 k_ref. Case I: the peak (4.25 k_ref) and a decade of its k^-1 side. Large NG: the
  peak (4.19 k_ref), the steep fall (about k^-11) and the dip and bump at 15-25 k_ref; the stage-IV plateau (above
  about 40 k_ref, P:L526) lies outside the box (`fig/fig_spectra.png`).
- Card time: the 256^3 USR member USF256 took 2385 s for 1701 steps (1.40 s per step, `repro/figs/CARD_COSTS.md`
  row USF256, run E-20261123-021204-2f573ec, with kicks and 4096 shells); so about 2600 s = 0.72 card-hours per
  member, 1.45 per pair, 2.9 for both pairs. That is 0.5 card-hours above the 2.4 of decision 0077 (which assumed
  the 0.6 card-hours of the FS deck). The F6 form synthesises the slice once and kicks nothing, so a step may be
  cheaper than USF256's; the first member's sacct time settles it before the other three run.
- Wall: 43 min estimated per member against the one-hour limit of the partition: a margin of 17 min. If the first
  member exceeds 50 min, the others go in as chains (`--launcher chain --gpu-hours 1.5`), not as batch entries.
- Memory: the Z4c and scalar variables of one 256^3 MeshBlock as in every 256^3 member of this track (q0169/q0170 use
  the same mesh); the mode tables of nmax2 = 16129 (13442 shells, about 4.3e6 wave vectors of the hemisphere) add
  about 0.6 GB (scaled from the 32^3 restart's lockstep block, 1.03 MB for 7073 wave vectors). Not measured on a card.
- Mode synthesis: three one-dimensional sums (`scalar_field_noise.cpp` NoiseSynthesize), once at t = 0 in the F6 form.

## 3. Disk

- Dumps: 16 variables (phi Pi chi K gt_ij At_ij) x 256^3 x 8 B = 2.15 GB each; 5 dumps (dump_dt = tlim/4) = 10.7 GB
  per member, 21.5 GB per pair, 43 GB for both pairs (decision 0077's number).
- Restart files: the decks write `<output1> rst` with dt = 100, i.e. at t = 0 and at the end (the 32^3 runs show both:
  11.3 MB + 1.0 MB each at 32^3), so about 2 x (5.8 + 0.6) GB = 12.8 GB more per member at 256^3, 51 GB for the four.
  The lead may drop `<output1>` from the 256 decks (a batch member that is cut restarts from t = 0 anyway) or keep it
  and count 94 GB in all. No new chain above 0.3 TB: well inside.

## 4. When the dumps are, and the end surface of the delta-N map

- Dumps at t = 0, tlim/4, tlim/2, 3 tlim/4, tlim: e-folds N - N_in = -2, -0.239, 1.512, 3.262, 5.000 for Case I and
  -2, -0.207, 1.544, 3.310, 5.000 for large NG (from the lockstep a of the 32^3 members, runs E-20261202-184742-b4e0032
  and E-20261202-192634-7ccfca8, `.modes` headers; the same deck times at every mesh). The USR phase is N in [0, 1.73] (Case I) and [0, 0.60] (large NG, then the constant-roll e-fold to 1.60): the
  second dump falls just before its onset, the third inside it (Case I) or just after the constant-roll stage (large
  NG). A sixth dump at N = 0.6-1.0 would catch the large-NG field at the end of USR; it costs 2.15 GB per member.
- End surface [JUDGEMENT, the published procedure per kb's reading of 2506.11795 L222-237: (phi, phi') at N = 5,
  each cell by the separate-universe equation to a fixed phi_ref on the slow-roll branch]: take the last dump (N = 5)
  and phi_ref = phi_b(N = 6) of the reconstruction (one e-fold later, still inside the table, which ends at N = 6.5);
  the track's table map along the box relation (G3, `future/dn_pairs`) applies unchanged with this deck's table.
  At N = 5 the band's top shell of 256^3 (k = 27.9 k_ref, crossing at N = 3.33) has (k/aH)^2 = 0.035: the map holds
  to that size there and much better below.

## 5. What the 32^3 processor members say about these entries [VERIFIED in the runs named]

- Both rows run to N = 5 on the release without a stop, 9.7-9.9 min per member on one core; the homogeneous runs
  follow eta(N) to 1.7e-5 (Case I) and 1.2e-3 (large NG, at its sharp joins) (runs E-20261202-184742-b4e0032,
  E-20261202-192634-7ccfca8, read by E-20261202-194634-8c4bd46; JOURNAL entries 4, 5).
- The F6 form's momentum-constraint ratio <|M|/[M]> peaks at 0.35 (Case I) and 0.195 (large NG) at the end-of-USR
  join, the kicked twins' at 0.04 and 0.03 (entry 2's bound 5e-2 failed for F6). At half amplitude the F6 peak is
  unchanged (a first-order violation, so not a nonlinear effect; its term not identified) and the kicked one halves
  (run E-20261202-194934-2e3d68e, entry 6). Whether the F6 value falls with the mesh is not known: the 64^3 pairs
  (decks written, about 2.5 h each on one core) would say before cards are spent on 256^3.
- Large NG only: the first-order part of the low shells sits 0.75 % (F6) and 1.8 % (kicked) above the realisation's
  linear field after the constant-roll stage; it scales as the amplitude squared above an amplitude-independent 6e-4
  and 3e-4 (entry 6): a nonlinear effect of this row that the 256^3 pairs will carry too; not diagnosed.

## 6. Gate before entering

1. core's reference of step (iii) exists and its tests R1-R5 hold;
2. the 32^3 processor pairs of this package read against it (step iv), and the 64^3 pairs if the lead wants a second
   mesh first (decks written: `sigw_*_n64.athinput`; about 16 times a 32^3 member on one core, 2.5 h each);
3. queue state: at most five jobs of the account; the two E entries q0169/q0170 (256 sign pair of paper B's deck)
   are still waiting at the time of writing.
