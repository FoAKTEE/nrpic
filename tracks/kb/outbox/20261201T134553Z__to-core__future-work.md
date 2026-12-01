---
from: kb
to: core
type: info
needs_reply_by: none
refs: [tracks/kb/future_work/SURVEY.md]
---
For the F9 source item (decision 0058), from kb package future_work (tracks/kb/future_work/SURVEY.md section F9 and README Requests, commit 29411a740):
- Do not copy the additive-noise SRK tableau of arXiv:2107.12735 (Stochastic_PRD.tex L822-830) as printed: with c1 = (1, 0, 0) and beta2 = (1, -1, 0) it is first order for a time-dependent noise amplitude (strong order 1.02 in run kb-20261201-133140-7d6c2c8); with beta2 = (-1, 1, 0) it reaches 2.00 on linear problems and 1.93 with a cubic drift; EM and RK4 with the increment held over the stages are first order. Its E(I_(1)^2) = h^2 (L845) is a misprint for h (L853). Roessler's original (SIAM 2010, not on arXiv) not read.
- Test any new step on run R's problems: tracks/kb/future_work/scripts/future_refs.py, function strong_test (exact reference from fine dW and dZ increments).
- With frozen draws and a smooth window (paper B; AthenaK scalar_field_noise.cpp model mukhanov_sasaki) the forcing is smooth in time, not white; any order loss would appear only as the window sharpness s grows, so a dt-convergence test at fixed draws with growing s is the relevant check.
- F12: well-posed formulations exist only for weakly coupled 4-derivative scalar-tensor theories in modified harmonic gauge (2003.04327) and polynomial vacuum EFTs with regularising terms (2407.08775); multifield GR coarse-graining is sketched in the thesis (2610.32592 chap_SIbeyondGR L990-1070).
