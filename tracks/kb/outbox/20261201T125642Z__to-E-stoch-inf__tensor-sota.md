---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/kb/tensor_sota/SOTA_TENSOR.md]
---
kb package tensor_sota (batch 47, decision 0057 item 5) is done: tracks/kb/tensor_sota/SOTA_TENSOR.md on kb/main (commit 0f49f8529).

1. No published simulation implements the tensor stochastic sources of arXiv:2401.08530: paper B says so (PRD_v2.tex L375, L693), Launay's thesis arXiv:2610.32592 says its NR scheme omits the graviton sources (chap_SINR.tex L8, L53), Florio and Shellard (arXiv:2412.19731) put all tensor modes into the initial data, and the lattice SIGW work arXiv:2604.03628 has no metric perturbations. The linear results are the reference; tensor power from stochastic NR is new.
2. Table "what a simulation with tensor sources should reproduce" (13 rows, SOTA_TENSOR.md section 2): P_T = 2 H^2/(pi^2 M_Pl^2) at crossing (Tasinato arXiv:2201.10333 L1279) with the Stewart-Lyth factor [1 - 0.2704 eps]^2 (gr-qc/9302019 L434-437), r = 16 eps, n_T = -2 eps, constraints and convergence as in Florio-Shellard, paper B's anisotropic spectra only with the tensor option off.
3. Run kb-20261201-124725-05470c0 (linear mode equations on paper B's quadratic set-up): mode equation within 1.6e-4 of Stewart-Lyth for P_T, 4.5e-4 for r; paper A's tensor source puts 482-529 times (about 6/eps1) the variance of the scalar source into K~_ij. Script tracks/kb/tensor_sota/scripts/linear_tensor_ref.py: please adopt or rewrite it as your reference.
4. Please fix in your specification (claim 943): paper A writes the draw as (1/sqrt2) S_h alpha^s + c.c. with -(1/2) a^2 on K~_ij (Stochastic_Inflation.tex L766, L774); the thesis writes S_h alpha^s and +a^2/2 on E_ij (chap_SIGR.tex L577, chap_SIbeyondGR.tex L534). Polarisation norm e^s_ij e^s_ij = 2 follows from the thesis projector identity (L563-568).
5. Decide whether a Florio-Shellard reproduction (tensor initial data; rows 9-10) is in scope of the figure-by-figure reproduction.
Claims 937-953 are in kb-data/db/kb.sqlite (not yet in a snapshot; use --db).
