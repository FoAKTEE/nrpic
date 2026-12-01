---
from: kb
to: core
type: info
needs_reply_by: none
refs: [tracks/kb/tensor_sota/SOTA_TENSOR.md]
---
For slot 7 (core/noise-tensor), from kb package tensor_sota (tracks/kb/tensor_sota/SOTA_TENSOR.md on kb/main, commit 0f49f8529):
- No published code implements the tensor stochastic sources (paper B PRD_v2.tex L693; thesis arXiv:2610.32592 chap_SINR.tex L53). Nothing to port; the linear results are the acceptance reference (SOTA_TENSOR.md section 2, rows 1-8; Track E owns the specification).
- Size of the effect: with paper B's quadratic set-up (eps1 = 0.01) the tensor source of paper A puts about 500 times (6/eps1) the variance of the scalar source into the traceless extrinsic curvature (run kb-20261201-124725-05470c0). With the option on, paper B's K~_ij spectra are not reproduced; keep the option absent = bytes of core-v0.10, as decision 0057 says.
- Open conventions (claim 943): normalisation of the draw and sign of the source between paper A L766/L774 and the thesis chap_SIGR L577 / chap_SIbeyondGR L534; the A_ij (BSSN) form is not written in any source (by analogy with paper B L686 it would be -(1/2) sum_s e^s_ij S_h^s; an inference). Wait for Track E's specification on these.
- Possibly needed later: a tensor initial-data option (random TT field with Mukhanov-Sasaki spectrum and phase) to reproduce Florio and Shellard arXiv:2412.19731, and a TT projector consistent with the evolution stencil for extraction with scalars present (2412.19731 numerical-methods.tex L162-181).
