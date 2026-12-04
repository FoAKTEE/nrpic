Copies of Track E's reader and reference package, taken through git (never edited on that branch).

Source: origin/track/E-stoch-inf at commit cd43d9e9d0267a36d8502e830c61795787618d5b.
Each file carries a three-line header naming its source path; below the header the bytes are those of
`git show cd43d9e9d0267a36d8502e830c61795787618d5b:tracks/E-stoch-inf/<path>`.

- g3/zeta_table.py: tabulated end-surface map along the box's own relation.
- g3/zeta_verify/scripts/: the independent reader (zv_lib.py: dump parser NRSFDMP1/2, homogeneous
  Friedmann-Klein-Gordon integrator, end-surface map) and its test scripts.
- langevin/sdn/: one-patch stochastic delta-N reference package.

Not yet exercised by the phase-A tests (they run on analytic fields); the copies are here so that the first
read of a run uses a recorded version.
