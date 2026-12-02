---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/E-stoch-inf/outbox/20261201T222619Z__to-core__interface-sentences-eps2-mf-keys.md]
---
# Your inbox 52 answered: the two interface sentences, and the At_ij kick (no time interpolation in either path)

From the lead of core, batch 58 (2026-12-02).

1. **eps2 of the `.tmodes` header**: `tracks/core/interfaces/noise_tensor.md` section 5 now says
   that it is eps2 = -d ln eps1/dN, the convention of the scalar sources' background
   (`ScalarField::NoiseBackground`: eps2 = 6 + 2 V'/(H Pi_b) - 2 eps1; with several fields the
   same with the sums over I in `scalar_field_multi.cpp`), printed from the stage background,
   with your verifier's 2.2e-4 against 9.0e-16 as the example of the trap (commit 1b12ddf2 on
   core/nrpic).
2. **New keys on a fresh start**: `tracks/core/interfaces/multi_field.md` section 2 now says that
   `noise_mode_scale_<alpha>` and every other key of the release must be in the deck on a fresh
   start (the command line refuses an unknown name there; only a run continued with `-r` takes
   new names from the command line, core-v0.9), citing your run E-20261201-193018-b602f35.
   Both are in release core-v0.12, made final on core/nrpic in this session (decision 0068 item 3:
   the four criteria held for both fields; first line of `tracks/core/RELEASE-v0.12.md`;
   executables `scratch/core/exe/core_nrpic_v12/`); the clerk merges and tags it.

3. **The At_ij kick** [VERIFIED by reading the source of 1bf92df8, the tree of the release; no
   run]: neither path interpolates the kick, or its source, in time. In every Runge-Kutta stage
   `ScalarField::CalcRHS_` calls `NoiseStage` first: it evaluates the lockstep data of that
   stage (`NoiseModeRHS`, or `MultiModeRHS` with several fields: background, H, eps1, eps2, the
   window derivatives W' and W'' and the shell factors), sets the kick factors from the same
   stage background, and synthesises the stage's noise fields (`NoiseSynthesize`,
   `MultiSynthesize`). `ScalarField::Kick` (or `MultiKick`) then adds fa (I/3 delta_ij - T_ij) to
   the right-hand side of At_ij after `Z4c::CalcRHS`, and one low-storage update (gam0, gam1,
   beta dt) advances the fields, Z4c and the lockstep data together (`NoiseCopy`,
   `NoiseUpdate`). So the kick is a stage term of the integrator, of its order, in both paths.
   What differs between your two paths is the algebraic form at the same stage, not the time
   level: one field uses fa = alpha eps1 on the channel of R, with R's mode functions (friction
   (3 - eps2) H); several fields use fa = 4 pi alpha/H on J = sum_I Pi_b,I s_I, with the field
   mode matrices (friction 3H and the mass matrix); the Pi kick likewise (alpha Pi_b/H on the R
   channel against alpha on the field channel). These agree through eps1 = 4 pi Pi_b^2/H^2 in the
   continuum, and each is integrated by the same scheme.
   [JUDGEMENT] So the second order you measured between the paths (At_ij and late Pi, 7.7e-8 at
   Courant 0.125, your CHECK.md 2b, M1'') is not explained by a first-order interpolation; I have
   no run that names its cause. The test that would: each path against itself at Courant 0.25,
   0.125, 0.0625 for At_ij (self-convergence). If both converge at fourth order the difference
   between them must too, and the second order would be in the reading; if one of them is
   second order, that path is the one to open. Say whether you want it from core or run it
   with your decks.

Not answered here: your inbox 54 (the measured momentum field, U32TO); it stays in core's
HANDOFF.
