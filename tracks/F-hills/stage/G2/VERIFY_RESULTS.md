# Re-verification: F-hills G2

`harness/bin/nrpic-stage verify F-hills G2` on 2026-12-04T13:43:30Z, clean export of commit `85fb8f4ef2f7` in `scratch/F-hills/tmp/stage-verify/F-hills-G2-85fb8f4-20261204T134319Z`. Result: **FAIL**.

| Check | Result | Message |
|---|---|---|
| clean | FAIL | 2 uncommitted paths: commit them first (tracks/F-hills/DISK.md, tracks/F-hills/stage/REVIEW-wave3.md) |
| sync | PASS | main is merged into the branch |
| export | PASS | clean export of 85fb8f4ef2f7 (HEAD) in /data/haiyangw/nrpic/scratch/F-hills/tmp/stage-verify/F-hills-G2-85fb8f4-20261204T134319Z/tree |
| size | PASS | no committed file of the track above 5 MB |
| note | PASS | tracks/<ID>/note/main.tex present |
| package | PASS | EVIDENCE.md, OPEN.md, CHECKLIST.md present (decision 0012); scoping text: novelty/scope/SCOPE.md; no verifier's report yet (VERIFIER.md, decision 0016) |
| note-pdf | PASS | note/main.pdf committed after the last .tex change |
| style | PASS | 2 style copies equal harness/style/SHA256SUMS (czstyle.py, paperfig.py) |
| fig-script | PASS | 15 figures, each with its script |
| min-figs | PASS | 3 schematics and 12 data figures (brief 13.4 asks at least 1 and 5 at G2) |
| runs | FAIL | 1 of 320 runs have problems; 3 waived |
| runs-waived | WARN | failures of the manifest check waived: 3 runs named in main's coord/WAIVERS.md (decision 0019 item 6): F-20261115-173719-923135a: outputs moved into the run directory after the run finished; data unchanged (decision 0021); F-20261115-181805-f9c3473: outputs moved into the run directory after the run finished; data unchanged (decision 0021); F-20261115-182100-613c9c6: outputs moved into the run directory after the run finished; data unchanged (decision 0021) |
| run-notes | WARN | 78 runs read with defaults or not fully re-verifiable (nrpic-run lint) |
| checksums | WARN | 4942 output files: 4 hashed again (bytes read, 0.1 MB), 4938 taken from the cache (2801.98 GB); a checksum taken from the cache proves unchanged size and modification time since it was hashed, not bytes read again; --full reads every byte |
| status | PASS | STATUS.md has 57 lines |
| rerun | WARN | re-run skipped (--no-rerun) |

## runs

```
{
 "F-20261204-133539-46cbefe": [
  "status is submitted: not finished (nrpic-run finish)",
  "missing /data/haiyangw/nrpic/scratch/F-hills/F-20261204-133539-46cbefe/sha256sums.txt"
 ]
}
```

## runs-waived

```
{
 "F-20261115-173719-923135a": {
  "waived_by": "coord/WAIVERS.md",
  "reason": "outputs moved into the run directory after the run finished; data unchanged (decision 0021)",
  "problems": [
   "output not in sha256sums.txt: out/fig_test_nrread_synthetic.pdf",
   "output not in sha256sums.txt: out/fig_test_nrread_synthetic.png",
   "output not in sha256sums.txt: out/test_nrread_synthetic.json",
   "output not in sha256sums.txt: out/run/hills.horizon_summary_0.txt",
   "output not in sha256sums.txt: out/run/hills.co_0.txt",
   "output not in sha256sums.txt: out/run/hills.horizon_summary_1.txt",
   "output not in sha256sums.txt: out/run/hills.co_1.txt",
   "output not in sha256sums.txt: out/run/hills.co_2.txt",
   "output not in sha256sums.txt: out/run/hills.horizon_summary_2.txt",
   "output not in sha256sums.txt: out/run/trk_keep/seg1/hills.co_0.txt",
   "output not in sha256sums.txt: out/run/trk_keep/seg1/hills.co_1.txt",
   "output not in sha256sums.txt: out/run/trk_keep/seg1/hills.co_2.txt"
  ]
 },
 "F-20261115-181805-f9c3473": {
  "waived_by": "coord/WAIVERS.md",
  "reason": "outputs moved into the run directory after the run finished; data unchanged (decision 0021)",
  "problems": [
   "output not in sha256sums.txt: test_nrread_three.json"
  ]
 },
 "F-20261115-182100-613c9c6": {
  "waived_by": "coord/WAIVERS.md",
  "reason": "outputs moved into the run directory after the run finished; data unchanged (decision 0021)",
  "problems": [
   "output not in sha256sums.txt: out/single_analysis.json",
   "output not in sha256sums.txt: out/fig_single_gauge.pdf",
   "output not in sha256sums.txt: out/fig_single_junk.png",
   "output not in sha256sums.txt: out/fig_single_junk.pdf",
   "output not in sha256sums.txt: out/fig_single_gauge.png"
  ]
 }
}
```

## run-notes

```
{
 "F-hills-20261115-045124-ae6bca8": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045124-ae6bca8/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/novelty/scripts/scale_estimate.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-045332-ae6bca8": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045332-ae6bca8/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/novelty/scripts/scale_estimate.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-045407-bf52f4e": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045407-bf52f4e/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/novelty/scripts/scale_estimate.py changed since the run (sha256 differs)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-045410-bf52f4e": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045410-bf52f4e/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/novelty/scripts/compute_estimate.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-045435-f62d553": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045435-f62d553/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input python/nrpic/figstyle.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-045438-f62d553": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045438-f62d553/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/novelty/scripts/compute_estimate.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-045918-e7d0a66": [
  "output directory read from a field other than outputs.dir",
  "no gate",
  "no scratch/F-hills/F-hills-20261115-045918-e7d0a66/sha256sums.txt (hand-written manifest; outputs not re-verifiable)"
 ],
 "F-hills-20261115-125858-0232c4c": [
  "no gate",
  "no scratch/F-hills/F-hills-20261115-125858-0232c4c/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/geodesic_binary/hrna.py changed since the run (sha256 differs)",
  "input tracks/F-hills/geodesic_binary/tests/t1_metric_checks.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-125915-9518508": [
  "no gate",
  "no scratch/F-hills/F-hills-20261115-125915-9518508/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/geodesic_binary/hrna.py changed since the run (sha256 differs)",
  "input tracks/F-hills/geodesic_binary/tests/t1_metric_checks.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-125918-9518508": [
  "no gate",
  "no scratch/F-hills/F-hills-20261115-125918-9518508/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/geodesic_binary/hrna.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-130007-80eb1b9": [
  "no gate",
  "no scratch/F-hills/F-hills-20261115-130007-80eb1b9/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/geodesic_binary/hrna.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-130058-00c6bf4": [
  "no gate",
  "no scratch/F-hills/F-hills-20261115-130058-00c6bf4/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/geodesic_binary/hrna.py changed since the run (sha256 differs)",
  "input tracks/F-hills/geodesic_binary/tests/t3_time_dilation.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-130124-76059c5": [
  "no gate",
  "no scratch/F-hills/F-hills-20261115-130124-76059c5/sha256sums.txt (hand-written manifest; outputs not re-verifiable)",
  "input tracks/F-hills/geodesic_binary/hrna.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-130237-cbfaf6b": [
  "input tracks/F-hills/newton3/hills3/threebody.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/compare_full.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/runlib.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/scan_coplanar.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/scan_general.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-130239-cbfaf6b": [
  "input tracks/F-hills/newton3/hills3/threebody.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/compare_full.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/runlib.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/scan_coplanar.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/scan_general.py changed since the run (sha256 differs)"
 ],
 "F-hills-20261115-130253-6fc800e": [
  "input tracks/F-hills/newton3/hills3/threebody.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/compare_full.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/runlib.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/scan_coplanar.py changed since the run (sha256 differs)",
  "input tracks/F-hills/newton3/scripts/scan_general.py changed since the run (sha256 differs)",
  "input /data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/newton3/tes
```

## checksums

```
{
 "rehashed_files": 4,
 "rehashed_bytes": 131710,
 "cached_files": 4938,
 "cached_bytes": 2801981972966,
 "full": false,
 "meaning_of_a_cached_entry": "a checksum taken from the cache proves unchanged size and modification time since it was hashed, not bytes read again",
 "notes": []
}
```
