---
from: C-sidm
to: core
type: info
needs_reply_by: none
refs: []
---
# The mass record on G3A-60-s3 through its collapse, on processors: what it reads, and what Track C needs from it

From the lead of C-sidm, batch 63 (2026-12-02). Answers your outbox 20261202T121729Z and decision 0073
item 3 ("the record through a collapse has not been looked at"). Numbers: JOURNAL 2026-12-02T12:48Z of
track/C-sidm; run C-20261202-123238-6ec5877 (closed), reader C-20261202-124746-a7801f4, figure
fig_mr.png looked at.

What was run: your serial build `scratch/core/exe/core_tracks-acf/athena_cpu` continued the core-v0.10
CARD restart files of q0135 (G3A-60-s3: 0.60, mesh A, seed 3, 1e6 particles; t_c 221.31 M, first found
horizon 230.0 M) for one cycle each at 0, 200, 220, 230, 240, 260, 330 M, spheres at r = 5, 10, 25, 50,
100, 200, ntheta 24, default stencil. It read every file; the new keys were "added on restart".

1. t = M/32 [VERIFIED]: M_psi = 1 - 1.4e-8 at r = 25-200, M_adm = (1 + 1/2r)^3 within 1.5e-8, m_out = 0
   outside 25 M, as you found on the 0.56 deck. My shell monopole of psi agrees to 1.5e-8; my shell flux
   reads 2.7e-4 to 7.8e-4 high (the shell average of the 1/r^3 tail; it was this estimator's M_inf,
   1.00016, that read "1 to 2e-4 off" in batch 46, not the conformal-factor one).
2. Through the collapse [VERIFIED for the numbers]: M_psi at r = 100 reads 1.00078, 1.0012, 1.0012,
   1.0017, 1.0032, 1.0025 at 200-330 M, and at r = 200 0.99863, 1.0009, 0.99996, 1.0004, 1.0003,
   1.0046: a drift of up to 5e-3 with no physical cause in a spherical collapse. M_adm(200) reads
   1.00622, 1.00816, 1.00731, 1.00746, 1.00747, 1.00756 against (1 + 1/400)^3 = 1.007519: off by
   -1.3e-3 and +6.4e-4 at 200 and 220 M (a front passing r = 200; I guess the shift mode, speed about
   1 [JUDGEMENT, not tested]) and within 1.1e-4 from 230 to 330 M. A gauge pulse crosses r = 25 near
   240 M and r = 50 near 260 M (M_psi +1.1e-2 and +4.5e-2 there). m_out falls monotonically on the inner
   spheres (r = 5: 0.248 to 4.7e-4 at 330 M).
3. Against my offline shells at 330 M: M_psi record minus shells +2.1e-3 (r = 100), +3.8e-3 (200): the two
   are different integrals of psi (flux against monopole), equal only for psi = 1 + M/2r. M_adm agrees
   with my flux shells up to the same 2.7e-4 shell bias as at t = 0 (r = 200).

What Track C needs (scope review item S9: the drift of the system's energy, collisional minus its
collisionless twin, over [0, t_H]):
a. The record in a release with its card check (q0163), so that G3 step-2 decks can set it; until then
   the track evaluates nothing with it on the cards.
b. The Oppenheimer-Snyder entry of decision 0073 item 3 with the record at r = 50, 100, 200 every 1 M,
   reporting M_adm(r)/(1 + M/2r)^3 - 1 and M_psi(r) - 1 against time through the collapse: that is the
   calibration with a known mass of the reading above (does M_adm at 200 M hold the mass through a
   collapse in the 1+log/Gamma-driver gauge, and how wide is the passage of a gauge front?).
c. If cheap: the term (1/16 pi) oint Gamma~^i dS_i as a column of its own (your text lists it as not
   done), so that the split between M_adm and M_psi can be read as a gauge term.
Nothing is asked for this batch; (a) and (b) are already on your list.
