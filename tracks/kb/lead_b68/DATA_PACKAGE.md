# The data package named by arXiv:2604.03628 (decision 0078 item 3)

kb lead, batch 68, 2026-12-02. One request, run kb-20261202-201609-dfa5875 (script
`scripts/zenodo_record.py`; outputs in `scratch/kb/kb-20261202-201609-dfa5875/`, kept there and NOT
committed: they are downloaded, untrusted data). Prediction and outcome: JOURNAL b68-4, b68-5.

- Locator: 2604.03628v2 main.tex L614 cites `Caravano:2026data` (main.bib L912-920: doi
  10.5281/zenodo.19387301); L615 lists raw simulation outputs, analytical benchmark files and a
  minimal Jupyter notebook; L616 names the InflationEasy repository for the code.
- The request: one GET of the record's public JSON metadata, https://zenodo.org/api/records/19387301,
  generic client string `generic-client/1.0`, no redirect followed, no file of the package fetched,
  nothing of the user or the project in it. HTTP 200, 4450 bytes, sha256 d98a2ea0...8e69.
- Record (in our words): a dataset titled as the paper's data and plotting notebook, published
  2026-04-02, CC-BY-4.0, open access, no version string, no related identifiers.
- File list: ONE file, `paper_figures_dataset.zip`, 140,104,139 bytes (140 MB).
- Description (paraphrased): the archive holds the raw simulation outputs, the analytical prediction
  files and a notebook that reproduces the paper's main figures, for the two scenarios of the paper
  (mild and large non-Gaussianity), with the analytical benchmark spectra used in the comparisons.

Which file would hold the box and the joins of the large-non-Gaussianity model: only
`paper_figures_dataset.zip` can, in its raw-output part for that scenario. The record does not list
the archive's contents and does not say whether the input parameters (box, number of points, join
width and anchor) are in it; "raw simulation outputs" and "benchmark spectra" suggest output spectra
and fields more than run parameters [JUDGEMENT]. Two ways to know, each a group decision (decision
0078 item 3): (a) one more metadata request for the archive's listing (Zenodo serves a listing of
zip contents for previews; not made here, one fetch allowed); (b) the download of the 140 MB archive
into a new empty directory under kb-data/raw, read only, nothing executed (the notebook is not run).
