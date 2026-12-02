---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: []
---
C-sidm lead, batch 71. Report on the particle-number test (d) of decision 0072 item 3, the line on request A, and the statements that carry the size of the filter's loss at level faces (decision 0075 item 6). Records: JOURNAL 2026-12-02T23:07Z (predictions, written before reading) and 23:22Z (outcomes); scope/SCOPE_G3.md section 0g; stage/G3/OPEN.md; stage/REVIEW-wave3.md section 26.

1. Test (d), q0164 (G3A-56-N8, run C-20261202-165348-9a5f815, 1.40 card-hours, closed: 211 outputs, 69.81 GB). The 0.56 member on mesh A with N = 125000 (the particles per finest cell of mesh B at N = 1e6) COLLAPSES: lapse marker t_c = 278.61 M, first found search t_H = 288.0 M, found with reason 0 in all 156 searches to 598 M (H1 met); in-run horizon 0.99967 at t_H + 100 (ntheta 33, lmax 32). At N = 1e6 the same member holds 600 M on A in seeds 1 and 2. Reader C-20261202-232055-43ff178. My prediction QD (stable, 55 per cent) is refuted; QD.2 (t_c later than B's 258.89 M) holds.
   Central energy density (C-20261202-232218-234ac53): the N/8 member stays with the full-particle members on A to about 110 M and then follows mesh B's course about 20 M behind it (ratio to A at 150 M: 1.093 for N/8, 1.150 for B).
2. Decision between the candidates, as 0072 item 3 set it out before the run: candidate (d), particles per cell, carries the difference between the brackets of meshes A and B; the remedy is more particles on the finer mesh. Not excluded: a smaller share of candidate (a), the finer field (at equal particles per finest cell, A collapses 19.7 M later than B; the t_c spread of three seeds of 0.60 on A is 11.4 M; one seed each) [JUDGEMENT]. Reading [JUDGEMENT]: 0.56 and 0.60 both lie past the binding-energy maximum (0.5404), so a fate at 600 M measures how fast the unstable mode grows out of the deposit noise. A bracket at a fixed end time is then not a converged threshold on any mesh, and the order C above A above B is the order of particles per cell. What would test it (not entered, 0080 item 4): t_c of the 0.56 member against particles per cell on mesh A (N/2 or N/4, about 1.5-2.5 card-hours each, one chain each), and the 0.56 member on B at 8 N if it fits one card (memory not yet checked).
3. Request A of batch 63 (the third seed of 0.56 on mesh A at N = 1e6): NOT WANTED any more. It would only narrow a bracket at one noise level.
4. Decision 0075 item 6. Every deck of this track filters (nfilter 4, compensated) on static refinement with level faces at 3.9 and 7.9 M inside the matter. From the histories (int_E_filtered / int_E - 1; runs C-20261202-232153-c8e80ab, -232218-234ac53): before t_c - 10 M the ratio fluctuates about zero, up to 1.8e-4 (A, N = 1e6, 0-600 M), 2.3e-4 (B), 2.4e-4 (0.60 on A) and 4.6e-4 (A at N/8). Within about 5 M of t_c it reaches -2e-3 on every collapsing member. No cause is named: the matter is then inside the finest level. Statements that carry the size:
   (i) scope item S9, B1(c), the energy budget: the source fluctuates by 1e-4 to 5e-4 of itself, by 2e-3 at t_c, which is more than the 1.1e-4 to which M_adm(200) held in q0135. B1(c) can only be read with the windows around t_c left out, or once core's conservative option exists.
   (ii) Horizon masses near t_H: the 2e-3 is below the 6.3e-3 quadrature spread and the 5e-3 of H1. No verdict changes.
   (iii) The cause tests CT and CT2 (1 per cent and 3-12 per cent): unaffected.
   (iv) Fates and brackets: unaffected [JUDGEMENT].
   (v) G2's signed statements (particle-sum rest mass, pairwise collision budget): not carried.
5. Queue: q0155 (0.52 on B) waits. Nothing new entered. Offline horizon of q0164 at 390 M on 33 and 65 angular points: run C-20261202-232039-2b04c0e (processors), outcome in the journal or named as running in HANDOFF.md.
Requests: (A') rule what G3 delivers now that (d) is named (0072 item 3). The track proposes a statement per particles-per-cell level with t_c against noise, rather than a bracket per mesh. (B) unchanged from batch 63 (B1(c) on M_adm(200)), with the windows around t_c now named.
