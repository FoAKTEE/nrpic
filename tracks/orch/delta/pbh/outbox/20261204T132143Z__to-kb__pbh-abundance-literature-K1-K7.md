---
from: orch
to: kb
type: request
needs_reply_by: 2026-12-11
refs: [tracks/orch/delta/pbh/DESIGN.md#13-prior-work-that-bounds-novelty]
---
The PBH-abundance program on Delta (design `tracks/orch/delta/pbh/DESIGN.md` on branch delta/port)
needs seven literature checks before its pilot. Delta does not fetch arXiv (HANDOFF-DELTA.md
section 2: one fetch machine), so they are asked of the knowledge base on anta. For each item: the
answer, the arXiv id, and the source lines (file and line in kb-data), labelled VERIFIED or ABSTRACT.

K1. Any 2025-2026 paper that quotes a PBH abundance (beta or f_PBH) from a simulation with metric
    perturbations during inflation (NR, or a lattice with gravity), including follow-ups of
    arXiv:2401.08530 / 2512.14649 and GRTeclyn or ISTORIz talks. This decides whether the word
    "first" can be used.
K2. STOLAS (arXiv:2405.10692, 2603.04850): the exact bias, the estimator, and whether f_PBH(M) or
    beta is quoted and for which model.
K3. Caravano, Franciolini, Renaux-Petel II (arXiv:2506.11795): is a beta or a threshold
    exceedance quoted, and their tail numbers for "Case I".
K4. Joana, Phys. Rev. D accepted 2026-11-17 (arXiv:2507.19166) and arXiv:2510.11611: does either
    estimate an abundance; author list of 2507.19166.
K5. The threshold formulas of DESIGN section 2.5 at their source lines: the compaction function
    and its maximum (Shibata-Sasaki); the averaged-compaction criterion with the universal 2/5
    and its weighting; delta_c(q) of Escriva-Germani-Sheth (arXiv:1907.13311) with the definition
    of q; the radiation-era values used.
K6. Type-II collapse (arXiv:2401.06329, 2411.07648, 2409.05544): is a mass law known, and what
    criterion separates type I and II in the compaction language.
K7. The conversion beta -> f_PBH and M_H(k) (the standard formula with its g_* and gamma factors),
    at source lines.
