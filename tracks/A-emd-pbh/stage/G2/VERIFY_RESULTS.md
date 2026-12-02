# Re-verification: A-emd-pbh G2

`harness/bin/nrpic-stage verify A-emd-pbh G2` on 2026-12-02T11:11:39Z, clean export of commit `23481ef7d4a1` in `scratch/A-emd-pbh/tmp/stage-verify/A-emd-pbh-G2-23481ef-20261202T111044Z`. Result: **FAIL**.

| Check | Result | Message |
|---|---|---|
| clean | PASS | worktree clean (outside the stage directory being assembled) |
| sync | PASS | main is merged into the branch |
| export | PASS | clean export of 23481ef7d4a1 (HEAD) in /data/haiyangw/nrpic/scratch/A-emd-pbh/tmp/stage-verify/A-emd-pbh-G2-23481ef-20261202T111044Z/tree |
| size | PASS | no committed file of the track above 5 MB |
| note | PASS | tracks/<ID>/note/main.tex present |
| package | PASS | EVIDENCE.md, OPEN.md, CHECKLIST.md present (decision 0012); scoping text: scope/SCOPE.md; verifier's report VERIFIER.md |
| note-pdf | PASS | note/main.pdf committed after the last .tex change |
| style | PASS | 3 style copies equal harness/style/SHA256SUMS (czstyle.py, paperfig.py, figstyle.py) |
| fig-script | PASS | 10 figures, each with its script |
| min-figs | PASS | 4 schematics and 6 data figures (brief 13.4 asks at least 1 and 5 at G2) |
| runs | FAIL | 3 of 409 runs have problems; 1 waived |
| runs-waived | WARN | failures of the manifest check waived: 1 runs named in main's coord/WAIVERS.md (decision 0019 item 6): A-20261121-064515-aa13c8f: the gate reviewer's failed first attempt; its scratch script was edited for the rerun A-20261121-064537-2bcf310 |
| run-notes | WARN | 55 runs read with defaults or not fully re-verifiable (nrpic-run lint) |
| checksums | WARN | output checksums not re-verified (--no-checksums) |
| status | PASS | STATUS.md has 37 lines |
| rerun | WARN | re-run skipped (--no-rerun) |

## runs

```
{
 "A-20261202-062750-f188241": [
  "status is submitted: not finished (nrpic-run finish)"
 ],
 "A-20261202-102910-0e8d04c": [
  "status is submitted: not finished (nrpic-run finish)"
 ],
 "A-20261202-110312-33d57a0": [
  "status is running: not finished (nrpic-run finish)"
 ]
}
```

## runs-waived

```
{
 "A-20261121-064515-aa13c8f": {
  "waived_by": "coord/WAIVERS.md",
  "reason": "the gate reviewer's failed first attempt; its scratch script was edited for the rerun A-20261121-064537-2bcf310",
  "problems": [
   "input /data/haiyangw/nrpic/scratch/A-emd-pbh/gate_review_G1/review_checks.py changed since the run (sha256 differs)"
  ]
 }
}
```

## run-notes

```
{
 "A-20261115-161947-09324e1": [
  "input tracks/A-emd-pbh/note/scripts/run_all.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-112500-61acbec": [
  "input tracks/A-emd-pbh/scope/scope_calc.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-112505-61acbec": [
  "input tracks/A-emd-pbh/scope/scope_calc.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-112625-e854f12": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113103-9832afd": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113108-9832afd": [
  "input tracks/A-emd-pbh/newton/scan_refs.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113152-cd9539e": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113223-5581665": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/check_criteria.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113244-8e0363b": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/check_criteria.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113446-024989f": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/check_criteria.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113608-374a41a": [
  "input tracks/A-emd-pbh/gauge/scripts/vonneumann.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)",
  "input athenak/src/z4c/z4c_calcrhs.cpp changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113614-374a41a": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113755-cac3c4b": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)",
  "input athenak/src/z4c/z4c_calcrhs.cpp changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113807-43300e5": [
  "input tracks/A-emd-pbh/gauge/scripts/bh2_onset.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113807-e02c969": [
  "input tracks/A-emd-pbh/newton/compare_snapshots.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113810-e02c969": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113822-87cba08": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-113921-ca3786e": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-114638-35ca5e4": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/predict.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/scan_disagreement.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-115120-2eb3117": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/check_criteria.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-115122-2eb3117": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/predict.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/scan_disagreement.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-115232-bee5b2e": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/predict.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/scan_disagreement.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-120425-80492f8": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/predict.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-125932-574c747": [
  "status 'failed (exit 1)' read as failed",
  "status 'failed (exit 1)' read as failed",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-125932-779f753": [
  "status 'failed (exit 1)' read as failed",
  "status 'failed (exit 1)' read as failed",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-130252-4290486": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-130256-a7374a4": [
  "input tracks/A-emd-pbh/criteria/emd_criteria.py changed since the run (sha256 differs)",
  "input tracks/A-emd-pbh/criteria/check_criteria.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-130300-efc25b0": [
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-153409-dc27b98": [
  "no gate"
 ],
 "A-emd-pbh-20261115-153415-dc27b98": [
  "no gate"
 ],
 "A-emd-pbh-20261115-153424-dc27b98": [
  "no gate"
 ],
 "A-emd-pbh-20261115-153437-dc27b98": [
  "no gate"
 ],
 "A-emd-pbh-20261115-153719-91b03d1": [
  "input tracks/A-emd-pbh/runs_ball/prep.py changed since the run (sha256 differs)"
 ],
 "A-emd-pbh-20261115-154250-527a6d1": [
  "input /data/haiyangw/nrpic/wt/A-emd-pbh/tracks/A-emd-pbh/periodic_threshold/inputs/peak_smr.athinput changed since the run (sha256 differs)"
```
