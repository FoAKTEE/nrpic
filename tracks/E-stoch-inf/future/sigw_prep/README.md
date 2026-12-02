# future/sigw_prep: the two potentials of the published induced-wave lattice calculation as tables

Helper package of Track E, batch 67 (2026-12-02). Decision 0077 item 1 step (ii) and the first half of step (iv);
scope text `../plan/sigw/SPEC.md`. Processors only (release core-v0.12 `athena_cpu`, one core per member), no card
time, nothing entered in the queue. Read `JOURNAL.md` first (derivation, predictions before every run, outcomes,
failed predictions kept), then this file's results, then `CARDS.md` (what the 256-cell card pairs will need).

Sources, read as text through `python3 -I` readers of `kb-data/raw/arxiv` (never copied): P = 2604.03628v2
`main.tex` (the induced-wave paper: table P:L390-436), U = 2410.23942v3 `main.tex` (USR on the lattice I, the paper
whose models P reuses, P:L359: template U:L148-158, join width U:L178, reconstruction and anchor U:L245-264, spectrum
U:L312-337, box U:L475-480), B = 1811.11158 (steepest growth, B:L111); kb's reading of the lattice set-up
(origin/kb/main `tracks/kb/outbox/20261202T181517Z__to-E-stoch-inf__lattice-setup-behind-2604.03628.md`).

(Results, files and requests: filled in at the end of the session; see below.)
