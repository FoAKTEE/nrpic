# First-Year Graduate Student Story Reviews (2026-12-07)

Reviews of `story_1000w.md` per `/paper-writing` Sec. 10.1 step 4.

## Reviewer 1: Numerical Relativity Graduate Student

- **Two-solver arc**: Clarify upfront how continuum meshless finite-mass (MFM) velocity bases and deterministic Stroud cubature + Cell-BGK packets complement one another rather than making Sec. 4 feel like a sudden pivot that invalidates Sec. 3.
- **Physical picture**: Add a two-sentence intuitive explanation of a Lagrangian velocity-basis element (a moving spatial cell carrying a small mixture of momentum-space blobs or "slots"), define "asymptotic-preserving", and expand MFM, AP-MFM, and BGK on first use.
- **Jargon and plumbing**: Strip sub-algorithmic details (kernel ridge regularization, quadrature sub-rules, Halton quaternions, Gamma majorant internals) from the high-level story; keep the physical obstacles and mechanisms. Explain plainly why contact-speed HLLC stops mass pumping and how harmonic conduction removes wall heating.
- **Cadence and precision words**: Cut overuse of "exact/identically/rounding precision" and format benchmarks as test -> failure mode -> resolution.

## Reviewer 2: Computational Astrophysics / Kinetic Theory Graduate Student

- **Translate NR insider terms**: Gloss ADM/Z4c as standard dynamical 3+1 general relativity, canonical $(x^i, u_i)$ (Darboux) coordinates as preserving flat Newtonian-like phase-space volume while guaranteeing subluminal motion, orthonormal face triads as the curved-space analog of Hopkins's face-normal frame, Valencia inversion as recovering fluid temperature/pressure from Eulerian energy/momentum, Killing invariants as conserved Kerr energy and axial angular momentum, and Staley's bound as the analytic moving-puncture central-lapse trajectory.
- **Pitch as a clean diff from Hopkins (2026)**: Lead with the fact that canonical $(x^i, u_i)$ preserves the flat flux-conservative form, so general relativity changes three well-defined pieces: local face projection, relativistic flux antiderivatives, and face-rest-frame slot pairing.
- **Unify kick cubature and persistent packets**: Explicitly tie Sec. 3's positive-weight kick cubature to Sec. 4's persistent Stroud packets, and state plainly the regime map (continuum MFM for noise-free smooth/collisional flows; Stroud+Cell-BGK for strongly sheared curved collisionless and thick-shock flows).

## Revisions Applied

Rewrote `story_1000w.md` to establish the unified regime map in Sec. 1, explain MFM velocity-basis slots and asymptotic preservation in plain language, gloss every GR and kinetic term once on first use, link Sec. 3's kick cubature directly to Sec. 4's persistent cubature packets, strip low-level plumbing from the narrative, and reorganize Sec. 5 around physical failure modes and resolutions.
