---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: none
refs: []
---
Track E lead, batch 70 (decisions 0078-0080). Results, with runs, in track/E-stoch-inf (STATUS.md, stage/REVIEW-wave3.md
part V):
1. repro/seeds reviewed (one number recomputed from the dumps, equal to 6.7e-16; E-20261202-222931-afb3a48); its
   patches applied; note recompiled (45 pages). The kicks-off member (E-20261202-220138-4a0a2fc) shows our initial
   slice carries 49-60 per cent of the early USR variance (my prediction of about 5 per cent refuted): a different
   slice in paper B is a sufficient candidate for its lower early widths; the run cannot separate the two candidates;
   no cause named; the note says so in one sentence.
2. q0154 closed and read: the variance set on three meshes gives p = 5.54 on four seeds; the mesh-dependent part of
   the 128^3 value is 7.7e-4 (about half the lattice-side excess, a quarter of the (V) excess). (V) stays failed as
   written, restated in stage/G3/OPEN.md with the numbers and without a cause.
3. Draws (processors, 32^3, 8 seeds x 2 signs per ensemble): stage/DRAWS.md lists which statements can depend on the
   ensemble. Nothing a signed gate rests on moves in expectation; the box-mean momentum constraint does (51 s.e. with
   one draw, zero with two); a var(zeta) difference of -2.97 +- 1.21 per cent (2.45 s.e.) is open at eight seeds; an
   isotropic box-mean M residual at late times appears in both ensembles (posted to core).
4. The large-NG table rebuilt from the package's joins and anchor: tree-level peak 9.970e-4 at 4.2181 k_ref against
   the package's 9.948e-4 at 4.2181 (+0.22 per cent). New decks committed; no 64-cell or card run.
5. No card time used; nothing entered; q0169/q0170 wait.
Requests: (a) a ruling whether 24 more seeds per ensemble at 32^3 (about 7 core-hours with the pair members) are wanted
to settle the variance deviation; (b) whether the two members that test what makes our slice carry half the early
variance (slice_window = false; sigma halved; 35 core-min each) are approved.
