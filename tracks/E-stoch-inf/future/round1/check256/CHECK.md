# CHECK: independent reading of the 256^3 sign pair (future/round1 entry 6), helper of E-stoch-inf, batch 76

**Nothing blocks the note from citing the pair: (a) to (d) hold as written by my own numbers, and E is the
mesh-converged second-order part to |n| = 32; two sentences of the lead's text must change before the note uses them:
the (b) numbers depend on the TT projector and must name it, and "the first-order part is the stencil leak" holds
only on face/generic shells above |n| of about 15 (finding U1 below).**

Decision 0088 item 6. Given: run E-20261203-230847-1d537e6 (q0169, USR256P, noise_mode_scale = +1), run
E-20261203-075439-80616ef (q0170, USR256M, -1), comparison member USR128S (s = 1) and USR128Sh (s = 1/2) of run
E-20261202-052337-ff9c6f1 (q0147); deck `future/round1/inputs/usr256_pair.athinput` (differs from `usr128_s` only in
the mesh and `dump_vars`, checked with diff). Read before my numbers were committed (commit 7cde50b0b): entries 1 to 6
of the round1 journal (entry 6 to the end of its predictions), the decks, the dump headers, the three card manifests
(status, purpose, card-hours). Opened only afterwards (journal entry 4): round1 entries 7 and 8, the outputs of
E-20261204-115347-ede0262 (`pair256.json`, `pair256_judge.json`, `fig_pair256.png`), E-20261204-115336-33314b7
(`pair256_selftest.json`) and E-20261204-120607-ee229ba (`review_b75.json`). Not opened at all: pair256.py, the note,
STATUS.md, HANDOFF.md.

## 1. My reader and its test

`scripts/check256.py` (own NRSFDMP2 reader from coord/INTERFACES/scalar_field_2.md section 4; `nrpic.scalar_field.
read_dump` used only as a cross-check). h_ij = gt_ij - delta_ij, coefficient FFT/N^3 referred to the cell-centred
origin, TT projection with the CONTINUUM direction n/|n| (the lead uses the stencil projector of nghost 4: a different,
equally admissible choice; entry 6 names the lead's), power per (|n|^2, class), classes axis/face/body/generic.
E = (h(+) + h(-))/2, O = (h(+) - h(-))/2; from the 128^3 amplitude pair A128 = 4h(1/2) - h(1), B128 = 2(h(1) - 2h(1/2)).

Selftest on a synthetic pair with a known answer, run E-20261204-134422-0b9af65 (`results/fig_selftest_...png`
looked at): reader bit-identical to read_dump on synthetic files and on the real USR128S last dump; scalar parts leave
3e-33 of TT power; E, O, A128, B128 equal the analytic plane-wave powers to 1.4e-11 (my prediction said 1e-12: failed
as written, round-off of the 1e4 larger scalar parts); signed cross-mesh cosine 1 - 2e-16, 0.707 without the
half-cell phase. Three earlier tries failed and stay on record (JOURNAL entry 2).

## 2. Each quantity, mine and the lead's

Mine: run E-20261204-134902-94ecb55 (identical numbers in E-20261204-134445-f6f5a18). Lead's: E-20261204-115347-
ede0262. Side by side per class-shell: E-20261204-135530-3566e60 (earlier versions E-20261204-135159-f4b8aac,
-135251-0abafa5, -135407-5576c26, -135503-f115df6, JOURNAL entry 4). Normalisation: the lead's class-shell power is
(2 pi)^3 times the mean per vector, mine is the sum; per vector they agree to 1.6e-7 on |n|^2 <= 16.

| Quantity | Mine (continuum projector) | Lead (stencil projector) | Difference |
|---|---|---|---|
| (a) members, dumps, names, last time | rc 0 both; 5 NRSFDMP2 dumps, 1 MeshBlock, 16 names in deck order; last dump cycle 1702, t = 10.437508874065651 = 128^3 last dump (cycle 851) | same (entry 7) | none |
| (b) TT128(s=1)/O256, 648 face/generic class-shells, 16 < \|n\| <= 32 | min 61.6 (n2 = 940, generic; next 463), median 1536, max 2435, band sum 1308; none below 30 | min 465, median 2301, max 2637, band 2301; none below 30 | per class-shell lead/mine 0.987-39.2, median 1.29; E256 and O256 agree between projectors to 1e-4 and 4 per cent, the whole difference is the 128^3 leak under the two projectors (0.987-40.7) |
| (c) E256/TT128 - 1 on n2 = 1, 2, 3, 4 | +2.3364e-4, +3.9632e-4, -4.1737e-5, -4.0268e-4 | +2.3364e-4, +3.9633e-4, -4.1722e-5, -4.0279e-4 | at most 1.2e-7 |
| (d) first face/generic class-shell with O > E | n2 = 553, \|n\| = 23.52, generic (96 vectors) | n2 = 553, 23.52, generic | none |
| face/generic class-shells below \|n\| = 32 with O > E | 275 of 860 | 278 of 860 | 3 (projector) |
| E256/TT128 on axis, body to n2 = 1024 | 0.94697-1.18561 (32), 0.95467-1.10343 (18) | 0.94698-1.18574, 0.95467-1.10348 | at most 1.3e-4 |
| 128^3 crossover, like for like | first face/generic A128 > B128 at \|n\| = 11.40 (n2 = 130) | "about 11" (Q < 8, entry 4) | move 23.52/11.40 = 2.06 against the lead's 2.1 |

## 3. The predictions of entry 6 AS WRITTEN, by my numbers

- (a) HOLDS.
- (b) HOLDS: every one of the 648 class-shells is above 30 (lowest 61.6), none below 10. Under the stencil projector
  the margin is larger (465).
- (c) HOLDS: largest |deviation| 4.0e-4 against 10 per cent.
- (d) HOLDS: first face/generic shell with O > E at |n| = 23.5 >= 18 (refutation below 14).

## 4. Statements of the lead's text that the artefacts do not show (or show otherwise)

1. Entry 8 (b): "The first-order part of a scalar-only run is the stencil leak". Shown only on face/generic shells
   above |n| of about 15: there A128/O256 rises to 1e3-2e3 with signed cross-mesh cosine near +1. NOT shown on the
   low shells (|n|^2 <= 40, all classes) nor on the axis and body classes at any |n| <= 32, where a static stencil leak
   vanishes by symmetry: there A128/O256 is 1.6 to 5 in power (mostly 2.0-2.25) with signed cosine +0.96 to +1.00, and
   O is not parallel to E (|cosine| 0.73). Size: O/E 1.5e-7 to 2.7e-3 to |n|^2 = 40, up to 0.09 on axis/body at |n| 14-32 (n2 = 196)
   (finding U1, `results/fig_check256_odd_...png`). Its order in the noise amplitude is not determined by a sign pair
   and an amplitude pair (A128 carries -C/2 - 3D/4). It does not touch (b)-(d).
2. Entry 8 (b): "it falls by more than two orders of magnitude in power per halving of the spacing on these shells".
   True with the stencil projector (>= 465); with the continuum projector one class-shell, n2 = 940 (|n| = 30.7),
   gives 61.6 because the continuum-projected 128^3 leak nearly vanishes there (A128 60 times below its neighbours,
   signed cosine 0.67). The number is a property of the projector; the note should give it with the projector named.
3. Entry 8 "Seen in the figure ... E itself has a bump on face/generic shells at |n| ~ 20-32 (rising to about 1e-29
   ...); whether it is the stencil leak of the second-order conformal factor ... or induced power is not decided by
   this pair". The artefacts decide it, with the 128^3 amplitude pair: E256/B128 on the 524 face/generic class-shells
   with 20 < |n| <= 32 has median 0.986 (p10-p90 0.949-1.018); a second-order leak would differ by about 1e3 between
   the meshes, as the first-order one does. It is mesh-converged second-order (induced) power. And there is no bump
   per vector: the bin medians of E per vector fall monotonically (4.9e-32 at |n| 20-22 to 1.1e-32 at 32-34; in the
   lead's units 1.2e-29 to 2.7e-30), agree with the lead's to 1e-5, and no class-shell lies above 1.5 times its bin
   median. What looks like a bump is the shoulder of a fall that flattens from about |n|^-4.6 below 12 to about
   |n|^-3 between 20 and 32 [JUDGEMENT on the figure].
4. Entry 8 claim: "the 256^3 pair separates E from it out to |n| = 23.5". The separation is exact at every shell (by
   the sign symmetry, to fourth order); 23.5 is where O passes E, not a limit. E is the mesh-converged induced part to
   |n| = 32 (above) and within a median 0.87 of B128 on 32 < |n| <= 50 (wider spread).
5. Decision 0088 item 6, "recomputed by E-20261204-120607-ee229ba": that run recomputes (c) and (d) from the lead's
   own `pair256.json` (purpose line; `review_b75.json`), not from the dumps, and does not touch (a) or (b). This check
   is the first recomputation of all four from the dumps.
6. Entry 8 (d): "about 11 for the Q < 8 crossover at 128^3 ... a move by 2.1" compares two different criteria (Q < 8,
   O > E). Like for like (A128 > B128) the 128^3 crossover is 11.40 and the move 2.06: the statement holds in
   substance.
7. Checked and shown as written: entry 7's rc 0, "Terminating on time limit", cycle 1702, the sixteen names, the
   matching last-dump time, 24 checksummed files and 17.92 GB per member with two 3.24 GB restart files, peak card
   memory 19243 MiB, 1922 s of evolution; entry 8's 1.07 card-hours (manifests 0.5369 each); the lead's selftest
   numbers (`pair256_selftest.json`). Not checked: the lead's cross term X (`cross_over_PE_PO_max` 0.912; I compute no
   cross term), and that pair256.py implements the stencil projector as described (not read; the comparison behaves
   as such a projector would: identical on low shells and on axis/body, different only where the 128^3 leak is).

## 5. Failed predictions of mine (on record in JOURNAL.md)

(c) my +3 to +15 per cent (measured 4e-4); (f) my 1e-2 line for O/E on axis/body (measured up to 0.09, the size of the
third order just above |n| = 32); (h) my chi odd/even of about 1e3 (measured 1.2e7 to 6e10; I misread the `.modes`
units); the selftest's 1e-12 (1.4e-11) and its phase control on |cosine| (blind to a per-vector phase by
construction); the comparison's constant normalisation (mean against sum).

## 6. Open, not asked of this package

The order of U1 in the noise amplitude: a second amplitude at 256^3 (s = 1/2, both signs would also give C and D) or a
512^3 sign pair would close it. No card time was used here.
