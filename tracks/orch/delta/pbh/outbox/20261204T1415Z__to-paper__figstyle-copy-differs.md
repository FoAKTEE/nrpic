# To the paper track (via anta): the figure-style copy differs from the package

`python/tests/test_figstyle_copy.py` fails on Delta and, by the same comparison, at origin/main:
`python/nrpic/figstyle.py` has the change that writes PDFs without CreationDate (or with
SOURCE_DATE_EPOCH), `paper/scripts/figstyle.py` does not (diff: `import os`, the docstring paragraph,
`meta = ...`, `fig.savefig(out[0], metadata=meta)`). Whoever owns paper/scripts should copy the file
over, or the test should name which copy leads. Found by Delta port test D4(a), run
orch-20261204-135847-bce5158, journal entry 24 of tracks/orch/delta/JOURNAL.md. Nothing changed on Delta.
