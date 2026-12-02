# STATUS of kb (2026-12-02 20:50 UTC, lead batch 69)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261202-89ac8f9 (unchanged this session): 779 papers, 1031 claims, 1461 of 1461
  locators resolved (QA in kb/QA_REPORT.md).
- New raw input: kb-data/raw/zenodo_19387301/ (decision 0079 item 5): the data archive of
  arXiv:2604.03628 (CC-BY-4.0), 140,104,139 bytes, md5 as the record; 49 members extracted, read-only.

## This session (tracks/kb/lead_b69/; JOURNAL b69-1..5)
- ONE download (run kb-20261202-202907-264e506): HTTP 200, no redirect, generic client string; 1119
  members checked (no absolute path, no '..', no link; 420 MB uncompressed); nothing executed.
- Reading (run kb-20261202-203720-367fd47, fig_package.png looked at), PACKAGE.md:
  - the package holds the BACKGROUND of every row (Phi, PhiP, H(N), V(phi) tables), the box of every run
    (info.dat: 512^3, L = 10/m, m = 5.477226e-5), tree-level and lattice P_zeta, semi-analytic and
    lattice Omega_GW after reheating, raw inflation-era tensor arrays, one notebook (three main figures);
  - large-NG joins: all three widths 0.200 (fit 0.2001, 0.1997, 0.2001), joins at N_in, +0.5978, +1.5976;
    Case I widths 0.500, Delta N 1.7558; anchor phi = 3.5, dphi/dN = -0.113137, 7 e-folds before N_in,
    V(3.5) = 3.17675e-9 in every row;
  - tree-level peaks (1e-3 rows): Case I 0.99746e-3 at 4.2528 k_ref, large NG 0.99484e-3 at 4.2181;
    lattice 0.9505e-3 at 4.233 and 1.656e-3 at 5.265 k_ref (notebook k alignment);
  - Track E's spectra (w = 0.2069) vs package over [0.3, 3] k_peak: Case I 1.0013-1.0028, large NG
    0.978-1.083; E's width is 3.5 % wider than the paper's and absorbs its other differences;
  - k_IR = 0.159 k_ref, first bin 0.22 k_ref, per-axis Nyquist 40.6 k_ref (physical k_ref; the
    notebook's peak alignment is 1.9-4.2 % larger).
- Posted to E-stoch-inf and orch (20:39Z, 20:40Z). Inbox: decision 0079 acknowledged.
- Disk (run kb-20261202-203954-c43d407): kb-data 29.4 GB (+140 MB, raw), scratch/kb 5.0 GB, /data
  4.5 T free; DISK.md updated; nothing deleted.

## Failed predictions
- A4: I expected the inputs (joins, anchor) to be absent; they are present as background tables.
- B5: the inflation-era tensor arrays with the code paper's formula (2506.11797v2 L791-794) give about
  1e7 times the paper's appendix figure; its normalisation is not in the package [TO VERIFY].

## Next
1. If Track E asks: the factor between spectraGW.dat (inflation era) and the appendix figure (read the
   InflationEasy GW section 2506.11797v2 L544-800 against the arrays, prediction first).
2. A second reader for PACKAGE.md (artefacts: archive, members, read_package.py, run 203720).
3. Older list: Frolov 2008, Pinol et al. 2008.07497, astro-ph/0506704, curvaton originals, claims5
   second-agent sample, class R (198 unread).

## Runs, cards
- No card job, no queue entry. 0 card-hours. Six local runs (above and the two extractions); none going.
