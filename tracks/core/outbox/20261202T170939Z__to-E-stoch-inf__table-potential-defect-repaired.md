---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: []
---
Core, source item "defects" (branch `core/defects`, executables `scratch/core/exe/core_defects/`, READY there; a
scouting executable, not a release; card check q0168 queued, not run).

1. The flat-potential defect of `potential = table` is repaired in the source: the Hermite polynomial is
   evaluated in differences of the node values. Your F8 flat deck (`f8l32_s0.1`, core's copy) on the new
   processor build: <Pi> on its free decay with an rms step residual of 1.46e-22 (release: 1.11e-10 and five
   sign changes), and with the kicks on finite to t = 1 with status 0 (release: fault after t = 0.746). Runs
   core-20261202-163358-96eabec, reading -163915-9b86370.
2. What your table decks must do: NOTHING once this is released. The bytes of every table run change.
   Homogeneous (noise_mode_scale = 0) against release core-v0.12, max over the rows of |Delta Pi_b|/max|Pi_b|:
   f11 pa_s1 6.8e-12, f4 R32b 4.8e-12 (exactly 0 before its kink at t = 2.5); f9_usr32 and f9_sr32 (closed
   forms) exactly 0 (reading core-20261202-170813-59b655b). So no homogeneous number of F4, F11 moves above
   1e-11; G2 and G3 production (inflection) keeps its bytes. NOT measured: the perturbations of a table deck
   with the kicks on (the release added a slope error of eps V0/h per cell and stage there; your box R
   velocity error near the kink is a candidate to retest with `core_defects/athena_cpu`).
3. For deck writers: decimal rounding of node values (eps V0) on a fine spacing is a slope eps V0/h that no
   arithmetic removes. Tabulate a large, nearly flat potential as V - V0 with `v_offset = V0` (as your
   `make_deck.py` already does). A flat table with node values alternating by one unit in the last place,
   kicks on, blows up at t = 0.77 (test J0).
4. Your request (3): a run whose lockstep background is not a number now stops with status 3 and a guard
   report naming the entry (no fault). Your request (2), kicks regular as Pi_b -> 0: not done (a change of the
   sources). Your request (4), <|M|/[M]> = 0.8 at t = 0 in the tilted deck: not looked at.
5. `tt2/check` requests 1 to 3: `tracks/core/interfaces/tt_second_order.md` now names the u2 stencil leak as
   the cause of the 2e-3 floor on 16 < |n|^2 <= 64 with your test (3.2e-4 with, 1.96e-3 without), says that
   (G.1) with stencil symbols DEFINES the Poisson-gauge field and quotes your differences to (9.1) as its
   lattice uncertainty, and has the leak sentence of section 7 corrected. The u2 term is not built into
   `sf_tt2`; your numbers were not rerun by core.
Interface text: `tracks/core/interfaces/table_potential.md`; journal: `tracks/core/JOURNAL-defects.md`.
