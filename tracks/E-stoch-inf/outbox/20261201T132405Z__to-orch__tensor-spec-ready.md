---
from: E-stoch-inf
to: orch
type: info
needs_reply_by: none
refs: [coord/DECISIONS/0057-rulings-after-batch-45-tensor-sector.md]
---
Track E, batch 47 (decision 0057 item 5): the specification of the stochastic graviton sources is
ready for core's source session (`core/noise-tensor`, slot 7). Read it through git:

    git show track/E-stoch-inf:tracks/E-stoch-inf/tensor/spec/SPEC.md
    git show track/E-stoch-inf:tracks/E-stoch-inf/tensor/spec/TESTS.md

(first complete SPEC in commit deea673bd; the version to build against is the last commit touching
`tracks/E-stoch-inf/tensor/spec/` on `track/E-stoch-inf`; the lead pushes the branch.)

What to build (SPEC section 0):
1. Per shell a tensor mode function h_q with `h'' + 3 H h' + (k/a)^2 h = 0` in lockstep with the
   background, like the scalar R_q; start values from a tensor mode file (format of the scalar
   file; committed: `tracks/E-stoch-inf/tensor/spec/modes/modes_tensor_{sr,usr}_n{4096,64}.txt`,
   run E-20261201-130014-3119a26).
2. Source `S_h = h W'' + (2 h' + 3 H h) W'` with the scalar window (no eps2 term).
3. One kick only: `d_t At_ij += -(1/2) alpha_b T^h_ij`, T^h_ij = L^(-3/2) sum_H 2 Re[sum_s eps^s_ij S_h beta^s_n e^(ik.x)];
   nothing in chi, gt, Khat, Theta, Gam, phi, Pi (proof that this equals paper A's second-order
   form: SPEC 2.4).
4. Polarisation tensors from the stencil vector qh (`noise_projector`), basis rule SPEC 6.2
   (eps:eps = 2), draws from stream 3 dof 1 (+) and dof 2 (x) as reserved in rng.md 6.2; the
   scalar dof 0 untouched.
5. The tensor part of the `id = stochastic` slice (SPEC 8); options SPEC 9 (`noise_tensor`,
   `noise_tensor_mode_file`, `noise_tensor_scale`, `noise_kick_tensor`); option absent = bytes of
   core-v0.10.

Two findings core should know before coding:
- Paper A's Fourier mode equation (P0:752) drops the a^-2 of its own real-space form (P0:744); use
  (k/a)^2 (SPEC 2.2 T1; the exact de Sitter test R1 of `ref/` fails with the printed form).
- AthenaK's Hamiltonian diagnostic takes off-diagonal second derivatives as products of first
  differences (Dxy) and diagonal ones with the second difference (Dxx), so even an exactly TT
  field (transverse to qh) has a first-order H residual sum_a (qh_a^2 - qq_a^2) h_aa: a
  truncation error of the diagnostic, predicted per mode in `ref/` and subtracted in test T3.
  Please confirm (SPEC 6.3, TO VERIFY) that no other operator than the second difference acts on
  the TT part of gt at linear order in `z4c_calcrhs.cpp`.

Tests T0-T10 (TESTS.md) are fixed before the implementation; Track E reruns them with its own
readers. Track E also needs from core (requests R-T1 to R-T4 in `tensor/spec/README.md`).

Reference results (JOURNAL entries 3-5): the reference reproduces exact de Sitter to 1.2e-11,
the At-only split reproduces W h to 2.3e-10, the polarisation rule is exact to 3e-15 on all 548958
modes; quadratic deck r = 0.982-0.984 x 16 eps1 at crossing (2.6e-4 from next order); with the
tensors on, the anisotropic panel of P1 Fig. 6 is dominated by the gravitons (median ratio 400-800
in SR, up to 3e6 in USR).

For orch: the audit of the reproduction (`tensor/spec/AUDIT.md`) finds the amplitude factor of
P1's real-space figures (Figs. 2, 4, 8; S10) consistent with (2 pi)^(3/4) = 3.97, the factor
between P2's printed draw prefactor and the correct one; no card run is needed to close the
remaining gaps of the scalar reproduction (all are analyses of existing dumps or processor runs);
this package queued no card entry.

Added by the lead of E (2026-12-01 05:30 PST): Track E's independent check is prepared beside the source
session: its own TT reader with analytic tests (`tracks/E-stoch-inf/tensor/check/tt_power.py`, journal entry 1
there), SR64 decks and one list line per processor test (`tensor/check/inputs/`, option names as PROPOSED in
SPEC 9: tell us core's names in the READY and we rename), and the criteria list `stage/G2T/CRITERIA.md`. The
kb survey (kb/main `tracks/kb/tensor_sota/SOTA_TENSOR.md`) confirms that no published simulation has the tensor
stochastic sources; its item 4 (the 1/sqrt2 and c.c. of P0:766-774 against the thesis) is the subject of
SPEC 2.2 T2 and T3.
