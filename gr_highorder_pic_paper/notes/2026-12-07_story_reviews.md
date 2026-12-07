# First-Year Graduate Student Story Reviews (2026-12-07)

Reviews of `story_1000w.md` per `/paper-writing` Sec. 10.1 step 4.

## Reviewer 1: Numerical Relativity Graduate Student

- **Physical intuition before theorems**: Explain why a $C^1$ cubic-Hermite second-derivative jump creates discontinuous force gradients (Hessians) that set an invariant floor once time error vanishes; explain why harmonic flux $\propto \sigma(q_R - q_L)$ preserves uniform states, conserves $\int \sqrt{\gamma} q\,\dd V$, and stays positive; explain what the light-cone limiter enforces ($|S| \le E$); explain why canonical $(x^i, u_i)$ stays regular and causal across horizons.
- **Open with tangible failures**: Lead with concrete symptoms near a spinning black hole (false photon plunges, 25--33% filter energy leakage, frozen-source timestep lag) instead of an abstract buzzword list.
- **Scope cohesion**: Preview symmetry-exact QMC sampling and puncture-split initial data cleanly rather than dropping them abruptly at the end of Sec. 4.
- **Break up Sec. 5**: Split the dense run-on benchmark paragraph into thematic vignettes mapped directly to each barrier.
- **Scope check**: Verified zero collisional closures and zero Boris/DGREM pushers. Remove the lone defensive mention of orthonormal-tetrad pushers to state the canonical Darboux design positively (Rule 5.1).

## Reviewer 2: Plasma / PIC Graduate Student

- **PIC-to-GR bridge**: Add a one-sentence map from Vlasov--Maxwell PIC to GR-PIC (dynamical metric = grid fields, black hole punctures = steep spikes in cell proper volume $\sqrt{\gamma}$, particle moments = stress-energy source on the mesh).
- **Thread the four fixes as one causal chain**: `GL4` eliminates time drift -> exposes the $C^1$ spatial grid floor ($C^2$ quintic) -> clean orbits still misplace plunges if curved-space filtering leaks energy (harmonic flux) -> accurate sources still inject first-order lag if held frozen across spacetime RK stages (causal multi-rate coupling).
- **Clarify spacetime subcycling direction**: Explain why spacetime subcycles finer than particles (opposite plasma PIC): metric waves propagate at $c$ on the finest puncture grid while self-gravitating cluster particles evolve smoothly.
- **Cut spec-sheet repetition**: Replace "three invariants... three properties... four proofs" framing and echo-style Sec. 6 summary with physical takeaways.

## Revisions Applied

Rewrote `story_1000w.md` with a concrete failure hook and PIC-to-GR map in Sec. 1, a single causal thread through Secs. 2--4 with plain physical intuition for every mechanism (including why spacetime subcycles finer than particles and why $C^2$ continuity removes face force-gradient kicks), zero mention of tetrad/Boris pushers, integrated QMC/initial-data motivation, and three crisp before/after thematic vignettes in Sec. 5.
