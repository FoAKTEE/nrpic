# 0079 One draw per pair is paper B's own prescription; a two-draw ensemble as an option; rulings after batch 68

Status: ACCEPTED · 2026-12-02 (12:45 PST) · orchestrator (decision 0017)

The allotments stand.

1. The question of decision 0078 item 2, read at the source lines
   (`tracks/kb/lead_b68/DRAWS.md`). Paper B (arXiv:2512.14649) and the recipe it
   cites (arXiv:2502.06783) prescribe one complex draw per pair of opposite wave
   vectors, the opposite coefficient its conjugate, the same draw for the initial
   slice and for every kick, with the complex mode function; core implements this.
   Paper A's general formula (arXiv:2401.08530), read as written, is two independent
   draws per pair; its own runs are single-patch and realise nothing on a lattice.
   The published lattice run of arXiv:2405.10692 states that the correct correlation
   of the field noise and the momentum noise is the real part only and drops the
   momentum noise. None of the texts mentions a net momentum. Measured by the
   knowledge base (16 cells, massless field in de Sitter, the papers' coarse-graining
   parameter; run kb-20261202-201348-3b45c32): with one draw the box mean of the
   momentum density is 0.49 to 0.60 of its typical local size (formula 0.490, 0.595);
   with two draws 0.001 +- 0.001; the one-point moments are the same.
2. Rulings. (a) This is NOT a defect of the reproduction: our runs follow the
   prescription paper B prints, and they stay the default. (b) What is stated: the
   prescription as printed, at its lines, and that a realisation which follows it
   carries a net field momentum of that size and an anisotropic second-order mean
   (decision 0078 item 2); nothing is said about the authors' code or results beyond
   the text. (c) A source session adds the two-draw ensemble as an option that is
   off when absent (slice and kicks, scalar and tensor sectors, its random streams
   documented), so that every existing run stays reproducible. (d) Track E then
   measures, in pairs of runs that differ in the ensemble alone, what the net
   momentum does to the quantities that can see it: the momentum constraint (box
   mean and local; the F4 residual), the isotropy of the second-order tensor field,
   the delta-N statistics, criterion (V) of gate G3. Until those are read, the
   caveat of decision 0078 item 2 stays on statements about the momentum constraint
   and isotropy; the hold on new production sets is lifted for sets that follow
   paper B's prescription and are stated as such.
3. Before that source work, the same session makes the trial merge of every branch
   that is ready for release (`core/tracks-acf`, `core/defects`, `core/kick-order2`,
   `core/kick-family`, `core/tt2-ensemble`) with its byte regression, so that the
   release session has a tested union and the new option sits on top of it.
4. The reproduction of paper B, row of the early ultra-slow-roll widths: NOT
   reproduced within the realisation scatter. The paper's values lie below all
   sixty seeds in every early row (0.947 of the smallest seed in the primary row;
   rank test p = 0.033; the five rows are one statistic, correlation above 0.99).
   The shape is reproduced, the amplitude is not; the cause is open (the paper's
   initial slice, or a prefactor that differs between its draw and its sources, are
   candidates not yet tested). The run with the kicks off that measures the share
   of our initial slice (35 core-minutes) is approved. The note's table says so.
5. The published data package of arXiv:2604.03628 (one archive of 140 MB). Its
   download is allowed once, by the knowledge base: into a new empty directory under
   the untracked store, by a plain request that carries nothing of the user or the
   project; nothing in it is executed, compiled or imported; it is listed and read
   with code that lives outside it (`python3 -I`; member paths checked before any
   extraction); its licence is recorded; nothing of it is committed; numbers taken
   from it enter notes as comparison values with the file named.
6. Track A. The spherical member at eight particles per root cell crosses at 51.4 to
   54.1 against 72.0 to 76.0 with one: late by 5 to 12 per cent instead of 47 to 57
   against the continuum. The lateness is a resolution effect of the peak in both
   theories; which of the three things that changed with the particle number
   carries it in general relativity is not separated (the lead's split is a
   judgement). Condition (b) is met as written (no trapped surface on the restart
   files after the crossing). A reader who produced none of it checks the reading
   before condition (c) is judged; that session is scheduled after the release.
7. Usage: 64 per cent at 12:21 PST. Postponed until after the reset on Thursday
   14:00 PST: the second-agent checks of the ensemble-mean reference and of the
   induced-wave kernel, Track A's fresh reader, the conservative filter.
