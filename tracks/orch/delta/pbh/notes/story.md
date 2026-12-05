# Story of the PRX paper (paper-writing skill, Sec. 10.1)

Notes outside the manuscript (7.3). Steps: 1 the story; 2 the 300-word version; 3 the 1000-word
version; 4 reviewer reports and the revision; 5 the main text in `note/main.tex`.
Results not yet obtained are marked *[pending]*; nothing marked so is claimed.

## 1. The story

**Central question.** How many primordial black holes does a single-field model of inflation make when
both steps that decide it, the far tail of the curvature perturbation and the collapse of the rare
peaks, are computed in full general relativity?

**Turning points.**

1. The standard chain approximates both steps exactly where black holes form. The tail comes from
   separate universes (no gradients after Hubble exit), and the collapse from thresholds fitted to
   spherical radiation-era simulations, applied to a compaction function read off the end of inflation.
2. The stochastic sources of numerical relativity are a finite set of frozen Gaussian amplitudes. So a
   simulation can be conditioned on the linear compaction of one patch and weighted exactly, which
   reaches the tail where black holes form with a few hundred simulations.
3. For the model studied (Case I: a transient ultra-slow-roll phase whose exit is its Wands dual), the
   inflaton moves in a single quadratic potential once the first transition is over. The field
   perturbation stays Gaussian, and the separate-universe map from the Gaussian curvature perturbation
   to the full one is exact, with a pole that bounds the tail. Full general relativity agrees: the field
   stays linear, and all the non-Gaussianity is the map.
4. Field theory, order by order, against this exact answer: every perturbative expansion of the tail
   (Edgeworth in the local non-Gaussianity parameters, one loop) leaves the exact tail before the
   collapse threshold at every amplitude studied; only maps applied to the field reach it. The abundance
   moves by orders of magnitude between orders.
5. On realistic three-dimensional peaks the averaged compaction criterion has no sharp threshold
   *[independent check pending]*. The collapse must be simulated. We evolve the peaks of the ensemble
   with their surroundings through Hubble re-entry to a trapped surface or dispersal in full general
   relativity with a radiation fluid *[pending]*, which fixes the threshold and the abundance
   *[pending]*.

**The single picture.** The ladder figure: the tail of the compaction function from each order of field
theory against numerical relativity, in the spirit of post-Minkowskian orders against numerical
relativity for binary scattering.

## 2. The 300-word version

Primordial black holes form from the rarest peaks of the curvature perturbation, so their abundance
depends exponentially on two things: the far tail of the perturbation left by inflation, and the
threshold above which a peak collapses after it re-enters the Hubble radius. Standard estimates take
the tail from separate universes, which drop spatial gradients after Hubble exit, and the threshold
from spherical simulations of the radiation era. Both approximations act where black holes form.

We compute both steps in full general relativity. During inflation, quantum fluctuations enter the
Einstein-scalar system as stochastic sources, a finite set of Gaussian amplitudes. Conditioning each
simulation on the linear compaction of one patch, with an exact weight, brings the tail within reach
of a few hundred simulations.

For a single-field model with a transient ultra-slow-roll phase, the inflaton moves in one quadratic
potential once the first transition is over. The separate-universe map from the Gaussian
curvature perturbation to the full one is then exact, and full general relativity confirms it: the
field stays linear, and the non-Gaussianity is the map. Against this exact tail, field theory fails
order by order. Every perturbative expansion leaves the tail before the collapse threshold, at every
amplitude studied, and only maps applied to the field reach it. The abundance changes by orders of
magnitude between orders.

The collapse step decides the rest. On realistic three-dimensional peaks the standard averaged
criterion gives no sharp threshold. We evolve the peaks of the ensemble, with their surroundings,
through re-entry to collapse in full general relativity with a radiation fluid, and obtain the
threshold and the abundance on realistic peaks *[pending]*. The amplitude of the power spectrum for
which black holes make all the dark matter follows *[pending]*.

## 3. The 1000-word version

### Introduction

Primordial black holes form when an overdense region re-enters the Hubble radius after inflation and
its own gravity overcomes the pressure of the radiation. Because the regions that collapse sit far in
the tail of the distribution, the abundance depends exponentially on that tail and on the collapse
threshold. A change of the threshold by a tenth, or a modest skewness of the curvature perturbation,
changes the abundance by orders of magnitude, and with it the amplitude of the power spectrum for
which black holes would make all the dark matter.

Two approximations stand between inflation and that number. The tail is computed in the
separate-universe approach: each Hubble patch evolves as an independent homogeneous universe after its
scale leaves the Hubble radius, and a stochastic version follows the quantum kicks it receives
[stochastic delta N; lattice versions]. The collapse is read from the compaction function of the final
curvature perturbation, with thresholds calibrated on spherical simulations of the radiation era. The
first approximation drops gradients and the momentum constraint exactly while the perturbation is
being generated; the second replaces the three-dimensional, non-Gaussian peaks of a real realization by
spheres.

We remove both. Section II states the model and the chain. Section III follows the generation of the
perturbation in full general relativity with stochastic sources and samples its tail exactly. Section
IV derives the separate-universe map of the model and shows that full general relativity reproduces
it. Section V compares field theory, order by order, with this exact tail. Section VI evolves realistic
peaks to collapse, and Section VII gives the abundance.

### The model and the chain (Sec. II)

The inflaton rolls slowly, enters a short phase of ultra-slow roll in which the friction of the
expansion stops it, and leaves that phase into a second slow-roll attractor. The power spectrum of the
curvature perturbation rises steeply to a peak and falls. We use the model the lattice studies call
Case I, at six peak amplitudes spanning the range from a nearly Gaussian tail to one that dominates the
abundance. The box holds the peak at its fourth harmonic, so every realization contains many peak-sized
regions and their surroundings.

From the final slice we read the curvature perturbation as the local number of e-folds to a surface of
fixed field, form the compaction function around each peak, and compare it with the collapse
threshold.

### Inflation in full general relativity (Sec. III)

The simulation evolves the Einstein equations with a minimally coupled scalar field in a periodic box.
Each Fourier mode is injected as a classical perturbation when it crosses a fixed fraction of the
Hubble radius, with the amplitude of its quantum mode function; from then on its evolution is fully
non-linear and relativistic. The randomness of a realization is a finite set of Gaussian amplitudes,
drawn once. The linear compaction of one patch is therefore an exactly Gaussian linear function of those
amplitudes. We set it to a chosen tail value and keep the rest of the draw, which gives an exact weight
for every realization; screening random seeds by a fast linear twin gives exact strata of the tail by
the same argument. Methods are in Appendices A and B.

### An exact map, and what full general relativity adds (Sec. IV)

In Case I the ultra-slow-roll phase and the final attractor are duals: the second slow-roll parameter
takes two values whose product with their complements to three coincide. The inflaton then sees a single
quadratic potential with constant curvature once the first transition is over. The field perturbation
obeys a linear equation with a constant mass and stays Gaussian. The separate-universe map follows in
closed form: the full curvature perturbation is minus twice the logarithm of one minus half the Gaussian
one. Its local non-Gaussianity parameters are exact fractions, and its pole bounds the tail. A
calculation of the bispectrum with the in-in formalism agrees, and adds a small shape-dependent part
from the first transition that the separate-universe calculation cannot see.

Full general relativity confirms the picture. Realizations paired with their linear prediction on the
same draws show the field linear to well below the sampling noise after the transition, while the
curvature perturbation read from them departs from the Gaussian exactly as the map says *[at reduced
resolution; full-resolution ensembles pending]*.

### Field theory against the exact tail (Sec. V)

The exact map is the reference against which each order of field theory can be judged, the way
post-Minkowskian orders are judged against numerical relativity for binary scattering. The orders are:
the Gaussian tail; the Edgeworth expansion to first order in the local non-Gaussianity; the expansion
with the trispectrum and the one-loop power; the quadratic and cubic maps applied to the field; and the
separate-universe map to all orders. For the compaction averaged over the collapse scale, every
perturbative expansion leaves the exact tail before the collapse threshold, at every amplitude. Field
maps fare better, and the cubic map reaches the threshold only at the largest amplitudes. The abundance
moves by orders of magnitude between orders, and the amplitude for which black holes make all the dark
matter falls as the order rises. Numerical relativity supplies the exact points of the figure *[pending:
the conditioned ensembles]*.

### Collapse of realistic peaks (Sec. VI)

The threshold enters the abundance as strongly as the tail does. On spherical peaks the volume-averaged
compaction inside the radius of its maximum collapses above a nearly universal value. On the
three-dimensional, non-Gaussian peaks of a realization this criterion separates nothing: the averaged
compaction of the located peaks sits at that value over a wide range of their linear amplitude
*[independent check pending]*. We therefore follow the peaks themselves. Each peak, with its
surroundings in the periodic box, becomes initial data for a radiation fluid coupled to the Einstein
equations shortly before re-entry; mesh refinement follows the collapsing region; a trapped surface or
the return of the lapse to its background value decides each run *[pending]*. Spherical peaks of known
threshold calibrate the method *[pending]*.

### The abundance (Sec. VII)

The weighted fraction of collapsing realizations gives the mass fraction of black holes as a function of
the peak amplitude *[pending]*. Set against the orders of field theory and against the spherical
criteria, it states how much the tail and how much the collapse contribute to the amplitude for black
hole dark matter *[pending]*.

### Conclusions

Through a transient ultra-slow-roll phase with a dual exit, the separate-universe map is exact and full
general relativity confirms it, while every perturbative expansion of the tail fails before black holes
form. What remains is the collapse of realistic peaks, which numerical relativity decides
*[pending]*.

## 4. Reviewer reports (three first-year graduate students: cosmology, numerical relativity, PBH/GW phenomenology) and the revision

Points raised by two or three readers, and the change made:

| Point | Change |
|---|---|
| Logic: "we remove both approximations", then the separate universe is exact; why sit through the NR method? | The story now says it outright: in this model the first approximation survives (NR finds the field linear and the map exact), so the uncertainty moves to the collapse, which only NR can settle. NR's role in the inflation stage is a test with a named target: gradients, the momentum constraint, and the shape-dependent bispectrum from the first transition, which separate universes miss. |
| Sampling method unreadable | State the problem (the events are too rare to sample), then the fix: force one patch to be rare and reweight it by its known Gaussian probability (importance sampling, exact because the sources are Gaussian). Screening by a linear copy goes to the appendix. |
| Equations written as words (duality, the map) | Displayed: the duality condition and the map. |
| Undefined terms: compaction function, curvature perturbation and delta N, momentum constraint, lapse, trapped surface, in-in, Edgeworth, Case I | One plain clause each at first use; Case I described by its expansion history; the lapse and trapped surface replaced by "a horizon forms or the region disperses" in the introduction. |
| "pole bounds the tail" is wrong (a logarithm has a branch point) | The map diverges at a finite Gaussian value; patches beyond it never reach the final attractor (trapped regions, a separate channel); the tail of the curvature perturbation is heavier than Gaussian. |
| Five orders, one list | Two families: expanding the probability (Edgeworth to first order in the local non-Gaussianity; with the trispectrum and one loop) and expanding the field (quadratic and cubic maps, the full map). |
| No numbers / no take-home for phenomenology | Numbers stay out of the prose (skill 4.1); the figure carries them. The take-home is stated qualitatively: the non-Gaussian tail lowers the amplitude needed for black-hole dark matter, and the choice of collapse criterion moves it by as much again; this amplitude sets the induced gravitational-wave signal that LISA and pulsar timing arrays target. |
| Roadmap boring | Replaced by the one-sentence-per-section physics summary of skill 2.4. |
| Post-Minkowskian analogy adds nothing for these readers | Kept as one clause in the ladder section only (the user asked for the figure in that spirit). |
| "separates nothing" unexplained; rests on a pending check | Stated as the observation (the averaged compaction of located peaks stays near the threshold value across their linear amplitude), with the diagnosis marked pending. |
| How the scalar box becomes fluid initial data | One sentence: the curvature perturbation read at the end of inflation sets long-wavelength (gradient-expansion) initial data for a radiation fluid while the peak is still outside the Hubble radius; constraints hold to that order. |
| Generality of a "tuned" model | Conclusions: the exactness relies on the dual exit; a potential that is not quadratic through the transition breaks it, which the second model tests. |

The main text in `note/main.tex` is drafted from this revision (step 5).
