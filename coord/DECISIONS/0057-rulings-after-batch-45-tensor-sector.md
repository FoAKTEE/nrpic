# 0057 Rulings after batch 45; the tensor sector of stochastic inflation

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.10` is on main (tag on 87da91ef, merge 8e2380066; byte regression
   75 of 75, card check job 5818, K1 to K4 held). The release clerk's record is
   accepted. Owed by core, as for v0.9: the byte comparison of the release processor
   build `.work/build_cpu_v10` against core's published `athena_cpu`.
2. Track B. The lead confirmed the three blocking findings of the scope review with
   numbers of its own; section 13 of `scope/SCOPE_G3.md` (A1 to A10) is accepted for
   step 1. Decision 0054 item 5 covers the lapse leg as well as the shift legs: a
   gauge leg is a pair of runs that differ in the gauge only, with the same particles
   and seed, and its partner must be named in the entry. Before step 2 a reader who
   did not write section 13 checks it against the review's blocking items.
3. Track C. The finding that the finder's default angular grid moves the area mass
   of a found surface (0.886 to 0.977 from lmax 4 to 16 on one member, runs
   C-20261129-085915-d16e623 and C-20261129-090225-d2723cc) goes to every owner: a
   horizon mass in a package states the angular grid, and is repeated once offline on
   a finer grid from a restart file. Criterion K1 stays failed as written. The
   surface integral of the total mass is item 0 of core's source list.
4. The cards stood idle from 2026-11-29 to 2026-12-01. Four entries of Track B waited
   on "worktree not clean": a local analysis started by the lead wrote a result file
   into the worktree after the lead's last commit, and no session of the orchestrator
   was running to see it. Rules from now on: (a) a session leaves no local run that
   writes into its worktree after its last commit (outputs go under `scratch/<ID>/`,
   the next session copies and commits them); (b) the orchestrator's waiter between
   rounds also ends when an entry has waited on a dirty worktree for an hour.
5. The tensor sector of stochastic inflation (user, 2026-12-01: the tensor modes of
   stochastic inflation are wanted together with everything else, and the whole
   simulation has to reproduce the state-of-the-art results).
   (a) Reading [the orchestrator's]: the stochastic source of the graviton degrees of
   freedom (arXiv:2401.08530, section "Stochastic gravitons"), which arXiv:2512.14649
   derives from but does not implement (its appendix on the 3+1 form says so), enters
   the code beside the scalar sources that exist at noise levels 0 to 2; the tensor
   power, primordial and scalar-induced, is extracted with the transverse-traceless
   projector, which the same paper leaves to future work; and the complete simulation
   reproduces the published results figure by figure, the anisotropic sector
   included.
   (b) Route (decision 0010): Track E specifies (equations with locators, reference
   solutions, tests and criteria written before the implementation) and audits the
   finished reproduction (decision 0028) figure by figure for what is still missing;
   the knowledge base reads what else is state of the art for tensor modes in this
   setting; core writes the capability into `athenak/src/` (slot 7, branch
   `core/noise-tensor`), with the option absent leaving the bytes of `core-v0.10`;
   Track E then checks core's implementation independently, a card check follows, and
   the capability is released as `core-v0.11`.
   (c) The capability is judged as an addendum to Track E's gate G2 (stage package
   `tracks/E-stoch-inf/stage/G2T/`, independent review) before any science statement
   rests on it. Track E's G3 on the scalar statistics goes on beside it and does not
   wait for it. Card time comes from Track E's allotment of 60.
6. Usage. The account's weekly window now reads 4 per cent and resets on Sunday
   2026-12-06 04:00 PST. The limits per five-hour window of decision 0032 stand
   (watcher at 95 per cent weekly and 80 per cent of the five-hour window); within
   them the rounds run at full width again, with one source session of Fable at a
   time.
