# 0086 Rulings after batch 74: several ranks; sums in another order; what is new in F1 and F2

Status: ACCEPTED · 2026-12-03 (17:45 PST) · orchestrator (decision 0017)

The allotments stand.

1. The stochastic module on several ranks (item S1 of the cluster plan; branch
   `core/sf-mpi` on release `core-v0.13`; executables `scratch/core/exe/core_sf-mpi/`;
   card check q0176 waits; its slot worktree stays clean and on its branch until the
   entry has run). With `<scalar_field> box_sums = ordered` (a fixed order of every
   box sum; always used on several ranks) 2, 4 and 8 ranks write every output file
   of one rank byte for byte: the slice and fifty steps at noise levels 0 and 1, the
   tensor sector, two draws, two fields, an evolving lapse; a restart written on N
   ranks continues on M; the sign-pair property holds bit for bit. One rank without
   the option keeps the bytes of `core-v0.13` (75 of 75; 180 of 180). Speed-up 1.96,
   3.99, 5.74 on 2, 4, 6 ranks at 64 cells on processors. Stops on several ranks:
   the consistent kicks, the mesh mode equation and noise level 2, refined meshes.
   Not tested by anybody: several cards (the MPI card build links; it has not run),
   more than 8 ranks. One timing run on 8 and 16 cores is approved when the load of
   the machine is low. It is released after its card check.
2. Differences that come from a changed ORDER of a sum (asked by that session: the
   ordered sums against the legacy one-rank run differ where both yardsticks of
   decision 0083 item 5 are zero or blind). Ruled as a third, a-priori criterion,
   stated before a comparison and usable only where the design shows that the order
   of a sum is the only change: a sum or mean of n terms may differ by at most
   (n - 1) 2^-53 times the sum of the absolute values of its terms; a field that
   depends on such sums at the first record by at most four units in the last place
   of its largest value; anything larger is judged by the two yardsticks. Clause K2
   of q0176 was amended to this before the card ran and stands as amended. Members
   of a pair of runs that may be compared across rank counts all set
   `box_sums = ordered`.
3. The two-draw ensemble, second agent (`tracks/E-stoch-inf/draws/check/CHECK.md`,
   derivation committed before core's was read): the derivation agrees term by term,
   the source implements it (the first draw is kept to 3e-9, the second is
   independent, every kicked quantity uses the same pair of draws), the momentum
   follows the formula in its own runs, and the tensor sector shows the same effect
   (18 to 23 standard errors with one draw, within 3 with two). Blocking: nothing,
   for what was run. One wording is corrected here and in the interface text:
   "the one-point moments are unchanged" holds for parity-EVEN quantities; same-point
   products with an odd number of derivatives, the momentum density among them, are
   what differs (this corrects decision 0080 item 2 and 0081 item 1). The open
   deviation of the variance is 2.2 derived standard errors at eight seeds
   (p = 0.026); the 24 further seeds stand approved.
4. What is new in findings F1 and F2 (`tracks/kb/novelty_f1f2/NOVELTY.md`, 35 queries
   outside the corpus, nine sources fetched): PARTLY for both. The mechanism of F1
   (one travelling wave per mode selects a direction) and its cure (two waves with
   independent phases) are stated in the lattice codes of preheating, and the rule
   that only the real part of the cross-spectrum is classical noise is in the
   stochastic-inflation literature; not found: that the numerical-relativity
   prescription uses the one-sided form, and what it gives in general relativity.
   The general statement behind F2 (the formalism is justified at linear order; the
   calculus, the time variable and the slicing of the noise are choices) is close to
   published; not found: its form in the constraints and the measured sizes. The
   orchestrator's earlier words to the user and in the plan, "not found in our
   corpus", were a search miss (two of the papers were in the corpus): corrected in
   `coord/PLAN-cluster-stochastic-inflation.md` and told to the user. A second
   reader checks the search before a paper claims anything.
5. Track A: the control of the spread pair (cubic cloud, uniform spread) crosses in
   the same bracket as the old member; its early lead closes. So the cloud does not
   change the lateness; the member with the new spread and the linear-cloud twin on
   the same build are entered as single jobs. The fresh reader's session is owed.
6. Usage: 13 per cent in the three hours after the reset, the amount of a day
   (decision 0085 item 1). Nothing more is started before Friday morning; then the
   sessions that read finished card entries, and one source session (the vacuum
   slice with the constraints, item S2).
