#!/usr/bin/env python3
"""make_batch.py <spec.json> <out.js>: build a batch workflow (decision 0020) from a spec.
spec = {"name": "...", "note": "...", "items": [
  {"type": "pkg", "owner": ID, "key": K},            package brief from scratch/orch/wave3_plans/<ID>.json
  {"type": "lead", "owner": ID},                      lead session of an owner
  {"type": "gate", "owner": ID, "gate": "G1"},        independent gate review
  {"type": "core-src", "key": K},                     core source package continued
  {"type": "core-merge", "version": "v0.5", "task": "..."},   merge by core's lead, then the release clerk
  {"type": "clerk", "version": "v0.8"},                        the release clerk alone (the merge on core/nrpic is done)
  {"type": "core-task", "key": K, "task": "...", "fable": false}   a session of core's lead with a free task
]}"""
import json, sys
ROOT = '/data/haiyangw/nrpic'
spec = json.load(open(sys.argv[1]))
core_js = open(ROOT + '/scratch/orch/nrpic-core-wave-3.js').read()
rounds_js = open(ROOT + '/scratch/orch/nrpic-rounds.js').read()
def grab(src, name, nxt):
    i = src.index('const ' + name + ' = ') + len('const ' + name + ' = '); j = src.index('\nconst ' + nxt + ' = ', i); return json.loads(src[i:j])
SRC = grab(core_js, 'SRC', 'CL'); CLERK = grab(core_js, 'CLERK', 'SLOT'); GATE = grab(rounds_js, 'GATE', 'AUX')
CLERK.setdefault('v0.7', CLERK['v0.6'].replace('core-v0.6', 'core-v0.7').replace('RELEASE-v0.6', 'RELEASE-v0.7').replace('_v06', '_v07').replace('CLAUDE.md must stay under 200 lines', 'CLAUDE.md: also bring the two Machine bullets on the step limit with a Gamma-driver and on restarts up to the release (the wording core proposes in its outbox message to orch of 2026-11-25 00:43Z; from this release a run writes its restart files on the termination signal and a chain does not count an attempt cut by a signal); keep the QUEUE CAP bullet as it is; the release builds use no card. The card checks of the merged build wait in the shared queue: name them as pending in the row, as the row of core-v0.6 once did'))
CLERK.setdefault('v0.8', "EXTRA PRECONDITION for this release: if tracks/core/RELEASE-v0.8.md on branch core/nrpic still contains the words NOT RELEASED, or says that the card check failed, change nothing and report that. " + CLERK['v0.6'].replace('core-v0.6', 'core-v0.8').replace('RELEASE-v0.6', 'RELEASE-v0.8').replace('_v06', '_v08').replace('CLAUDE.md must stay under 200 lines', "CLAUDE.md for this release: in the section Machine replace the sentence that begins 'Two older restart defects remain' by what release core-v0.8 does (a continued run keeps its tracker file and appends to it, writes the header lines of the mesh history once, and keeps the record of *.cons.hst on one rank; on several MPI ranks the record due at the next cycle is still lost: tracks/core/stage/G2/OPEN.md); in the row of core-v0.7 replace the words about its pending card check by the outcome core records (tracks/core/RELEASE-v0.7.md or RELEASE-v0.8.md on core/nrpic); keep the QUEUE CAP bullet exactly as it is; CLAUDE.md may grow to 215 lines. Also in your write scope for this release: harness/style/figstyle.py: apply core's proposal (git show core/nrpic:tracks/core/outbox/20261125T150036Z__to-orch__figstyle-pdf-without-date.md: the PDF is saved without a creation date, SOURCE_DATE_EPOCH honoured) so that it equals python/nrpic/figstyle.py of the release in that function, then run harness/tests/test_style.py (it must pass). The release builds use no card"))
CLERK.setdefault('v0.9', "EXTRA PRECONDITION for this release: if tracks/core/RELEASE-v0.9.md on branch core/nrpic still contains the words NOT RELEASED, or says that the card check failed, change nothing and report that. " + CLERK['v0.6'].replace('core-v0.6', 'core-v0.9').replace('RELEASE-v0.6', 'RELEASE-v0.9').replace('_v06', '_v09').replace('CLAUDE.md must stay under 200 lines', "CLAUDE.md for this release: the new row names what the release changes WITHOUT an option (the deposit at level faces: the compensation pass conserves across a level face, the linear cloud with deposit_fine_shape leaves no share in a finer block: every refined run with compensation or that option changes from its first deposit) beside its options (parameters added on a restart; <fastflow> start_scan_<n>, trapped_tol_<n>); in the section Machine add one sentence: with the default flow the horizon finder crawls for horizons of mass far from one, use <fastflow> flow = shear with mass_tol 1e-5 and polishing, and set start_time_<n> and stop_time_<n> in nrpic_cf decks (the defaults never search). Keep the QUEUE CAP bullet exactly as it is. CLAUDE.md may grow to 220 lines; if it would pass that, shorten the rows of core-v0.3 to core-v0.5 to their option names and evidence paths, changing no fact. The release builds use no card"))
CLERK.setdefault('v0.10', "EXTRA PRECONDITION for this release: if tracks/core/RELEASE-v0.10.md on branch core/nrpic still contains the words NOT RELEASED, or says that the card check failed, change nothing and report that. " + CLERK['v0.6'].replace('core-v0.6', 'core-v0.10').replace('RELEASE-v0.6', 'RELEASE-v0.10').replace('_v06', '_v10').replace('CLAUDE.md must stay under 200 lines', "CLAUDE.md for this release: FIRST fold the four rows of the releases core-v0.3 to core-v0.6 in the table 'What exists' into ONE row ('Releases core-v0.3 to core-v0.6' with one line naming what each added in a few words, the same source paths, and as evidence tracks/core/CHANGELOG.md, the RELEASE-v0.x.md files and coord/INTERFACES/), changing no fact and removing nothing a reader needs to find an option (the changelog lists every option); then add the row of core-v0.10 in the form of the core-v0.9 row. It names what the release changes: a run with <particles> deposit_adaptive is continued exactly from a restart file (no release before it does: a chain that was cut and continued with that option under an older build did not repeat its uninterrupted evolution); a particle whose Lorentz factor is not finite is removed with a reason of its own and counted instead of deposited, the guard tests the deposited sources, <particles> badmetric_max (100 when absent); <particles> interp_lapse_bound. In the section Machine replace the sentence on restarts being exact accordingly (exact for periodic set-ups and for the particle state; with deposit_adaptive only from core-v0.10 on). Keep the QUEUE CAP bullet exactly as it is. CLAUDE.md must end at 220 lines or fewer. The release builds use no card"))
CLERK.setdefault('v0.11', "EXTRA PRECONDITION for this release: if tracks/core/RELEASE-v0.11.md on branch core/nrpic still contains the words NOT RELEASED or the words HELD FOR RULING, or says that the card check failed, or that Track E's independent check found a blocking failure, change nothing and report that. " + CLERK['v0.6'].replace('core-v0.6', 'core-v0.11').replace('RELEASE-v0.6', 'RELEASE-v0.11').replace('_v06', '_v11').replace('CLAUDE.md must stay under 200 lines', "CLAUDE.md for this release: FIRST fold the two rows of the releases core-v0.7 and core-v0.8 in the table 'What exists' into ONE row ('Releases core-v0.7 and core-v0.8' with what each added in a few words, the key option names, the same source paths, and as evidence tracks/core/CHANGELOG.md, the RELEASE-v0.x.md files and coord/INTERFACES/), changing no fact and removing nothing a reader needs to find an option; then add the row of core-v0.11 in the form of the core-v0.10 row. It names what the release adds: the tensor (graviton) stochastic sources of inflation beside the scalar ones (<scalar_field> noise_tensor and its options as the changelog lists them; uniform mesh, one rank; at noise level 2 with uniform coefficients), the tensor part of the stochastic initial slice, the transverse-traceless extraction python/nrpic/sf_tensor.py, the new outputs; with the option absent the bytes of core-v0.10; what is tested (card check, Track E's independent check) and what is not done. Also copy the new interface text noise_tensor.md and the changed rng.md to coord/INTERFACES/. Keep the QUEUE CAP bullet exactly as it is. CLAUDE.md must end at 220 lines or fewer. The release builds use no card"))
CLERK.setdefault('v0.12', "EXTRA PRECONDITION for this release: if tracks/core/RELEASE-v0.12.md on branch core/nrpic still contains the words NOT RELEASED or the words HELD FOR RULING, or says that the card check failed, or that Track E's independent check found a blocking failure, change nothing and report that. " + CLERK['v0.6'].replace('core-v0.6', 'core-v0.12').replace('RELEASE-v0.6', 'RELEASE-v0.12').replace('_v06', '_v12').replace('CLAUDE.md must stay under 200 lines', "CLAUDE.md for this release: FIRST fold the two rows of the releases core-v0.9 and core-v0.10 in the table 'What exists' into ONE row ('Releases core-v0.9 and core-v0.10' with what each added in a few words, the key option names, the same source paths, and as evidence tracks/core/CHANGELOG.md, the RELEASE-v0.x.md files and coord/INTERFACES/), changing no fact and removing nothing a reader needs to find an option; then add the row of core-v0.12 in the form of the core-v0.11 row. It names what the release adds: two to four minimally coupled scalar fields with their stochastic sources (<scalar_field> nfields and its options as the changelog lists them; potentials as a sum of single-field kinds with a bilinear or biquadratic coupling; the initial slice for several fields; uniform mesh, one rank, noise levels 0 and 1), the tensor sector beside them, and the lean dump <scalar_field> dump_vars; with the options absent the bytes of core-v0.11; what is tested (card check, Track E's independent check, which found core's initial slice right and the specification's wrong on a turning trajectory) and what is not done. Also copy the new interface text multi_field.md and the changed rng.md to coord/INTERFACES/. Keep the QUEUE CAP bullet exactly as it is. CLAUDE.md must end at 220 lines or fewer. The release builds use no card"))
pre = core_js[core_js.index('const ROOT = '):core_js.index('const SRC = ')]
fn = core_js[core_js.index('const CW = ROOT'):core_js.index('// release candidate v0.4')].replace("phase: v === 'v0.6' ? 'Round' : 'Release ' + v", "phase: 'Core'")
OWN = {'A-emd-pbh': 'track/A-emd-pbh', 'B-emd-gw': 'track/B-emd-gw', 'C-sidm': 'track/C-sidm', 'D-bh-dress': 'track/D-bh-dress', 'E-stoch-inf': 'track/E-stoch-inf', 'F-hills': 'track/F-hills', 'kb': 'kb/main', 'core': 'core/nrpic'}
READ = {'core': 'verification suite 834-860; stage gates 674-686; core track sheet 688-706', 'A-emd-pbh': 'problem S1 335-365; track sheet 708-725; verification suite 834-860', 'B-emd-gw': 'problem S2 366-379; track sheet 727-745; verification suite 834-860', 'C-sidm': 'problem S3 380-393; track sheet 747-764; verification suite 834-860', 'D-bh-dress': 'problem S4 394-405; track sheet 766-783; verification suite 834-860', 'E-stoch-inf': 'problem S11 445-465; track sheet 785-802; verification suite 834-860', 'F-hills': 'problem S12 466-492; track sheet 804-822; verification suite 834-860', 'kb': 'knowledge base 1218-1461'}
items = []
for it in spec['items']:
    it = dict(it)
    if it['type'] == 'task':                 # a free brief for an owner, run as a package session
        it['type'] = 'pkg'; it.setdefault('title', it['key']); it.setdefault('card_hours', 0); it['inline'] = True
    if it['type'] == 'pkg' and not it.get('inline'):
        plan = json.load(open(ROOT + '/scratch/orch/wave3_plans/%s.json' % it['owner']))
        pk = {p['key']: p for p in plan['packages']}[it['key']]
        it.update(title=pk.get('title', ''), task=pk['task'], card_hours=pk.get('card_hours', 0))
    if it['type'] == 'core-src':
        it.update({k: v for k, v in [h for h in SRC if h['key'] == it['key']][0].items()})
        it['type'] = 'core-src'
    if 'owner' in it:
        it.update(wt=ROOT + '/wt/' + it['owner'], branch=OWN[it['owner']], read=READ[it['owner']])
    items.append(it)
NOTE = ("BATCH '" + spec['name'] + "' (decision 0020: batches are sized to the five-hour usage window; each session works on something it can finish; coord/RUNBOOK.md). Release core-v0.4 is on main since 2026-11-20 (tag core-v0.4; CLAUDE.md names its executables and capabilities; announcement in tracks/orch/outbox/). Earlier sessions of wave 3 (a burst cut by the usage limit on 2026-11-20 14:35 PST, and batch 1 of the same evening, which finished) left reports in " + ROOT + "/scratch/orch/wave3_reports/<owner id>.md and briefly in " + ROOT + "/scratch/orch/batch1_result.json; sessions that were cut may have left uncommitted work in the worktree: continue your own package from it and leave other packages' files alone. No lead follows a package session in this batch unless your task says so: push your own commits when your work is closed (git pull --no-rebase --no-edit, then git push origin <branch>). " + spec.get('note', ''))
LEADNOTE = ("This is a lead session of wave 3 for the packages that have finished since the last lead session of this owner (their reports: the report files named above; their README and JOURNAL in the package directories; the plan in tracks/<ID>/PLAN-wave3.md). Where the rules above say wave 2, read wave 3 (review file tracks/<ID>/stage/REVIEW-wave3.md). Uncommitted files of sessions that were cut: commit what belongs to finished work; leave packages still in progress alone and list them, with what remains, in HANDOFF.md. Card jobs of this owner still queued or running: name them with what reads them. Gates already signed are in coord/GATES.md.")
meta = "export const meta = {\n  name: 'nrpic-batch',\n  description: " + json.dumps('Batch ' + spec['name'] + ' of wave 3 (sized to the five-hour window): ' + spec.get('what', '')) + ",\n  phases: [\n    { title: 'Core', detail: 'merges, release clerk, source packages' },\n    { title: 'Tracks', detail: 'packages, leads, gate reviews', model: 'opus' },\n  ],\n}\n\n"
body = ("const NOTE = " + json.dumps(NOTE) + "\nconst LEADNOTE = " + json.dumps(LEADNOTE) + "\nconst GATE = " + json.dumps(GATE) + "\nconst CLERK = " + json.dumps(CLERK) + "\nconst ITEMS = " + json.dumps(items, indent=1) + "\n" + fn + r'''
function brief(r) { return r ? { status: r.status, established: (r.established || []).slice(0, 5).map(x => String(x).slice(0, 400)), open: (r.failed_or_open || []).slice(0, 5).map(x => String(x).slice(0, 300)), requests: (r.requests || []).slice(0, 4).map(x => String(x).slice(0, 250)) } : { status: 'no report' } }
async function one(it) {
  if (it.type === 'pkg') {
    const dir = 'tracks/' + it.owner + '/' + it.key
    const r = await agent(c3(it.owner, it.wt, it.branch) + '\n' + NOTE + '\n\n' + helperRules(it.owner, dir) + '\n\nBrief line ranges to read if your task needs them: ' + it.read + '\n\nWORK PACKAGE ' + it.key + ' (' + it.title + '), directory ' + dir + ', card time at most ' + (it.card_hours || 0) + ' card-hours. The brief was written by the planner of this owner on 2026-11-20 (tracks/' + it.owner + '/PLAN-wave3.md); where it waits for a core release, release core-v0.4 now exists:\n' + it.task,
      Object.assign({}, OPUS, { label: it.owner + ':' + it.key, phase: 'Tracks', schema: SUMMARY }))
    return [{ label: it.owner + ':' + it.key, r: brief(r) }]
  }
  if (it.type === 'lead') {
    const r = await agent(c3(it.owner, it.wt, it.branch) + '\n' + NOTE + '\n\n' + leadRules2(it.owner, it.branch) + '\n\nBrief line ranges to read: ' + it.read + '; stage gates 674-686; context protocol 957-1004.\n' + LEADNOTE.split('<ID>').join(it.owner) + (it.extra ? '\n' + it.extra : '') + LEADX,
      Object.assign({}, OPUS, { label: it.owner + ':lead', phase: 'Tracks', schema: LEAD_SCHEMA }))
    return [{ label: it.owner + ':lead', r: r ? { paused: r.paused, summary: String(r.summary || '').slice(0, 2600), gates_complete: r.gates_complete || [], failed: (r.failed || []).slice(0, 6).map(x => String(x).slice(0, 200)), next: (r.next || []).slice(0, 3).map(x => String(x).slice(0, 250)), requests_to_orch: (r.requests_to_orch || []).slice(0, 6).map(x => String(x).slice(0, 300)), runs_pending: (r.runs_pending || []).slice(0, 5) } : { status: 'no report' } }]
  }
  if (it.type === 'gate') {
    const r = await agent(c3(it.owner, it.wt, it.branch) + '\n' + NOTE + '\n\nOwner id <ID> = ' + it.owner + '.\n' + GATE.split('%s').join(it.gate),
      Object.assign({}, OPUS, { label: it.owner + ':gate-' + it.gate, phase: 'Tracks', schema: GATE_SCHEMA }))
    return [{ label: it.owner + ':gate-' + it.gate, r: r || { status: 'no report' } }]
  }
  if (it.type === 'core-src') {
    const r = await fable(solo(it, NOTE + '\n\n'), { label: 'core:' + it.key, phase: 'Core', schema: SUMMARY })
    return [{ label: 'core:' + it.key, r: brief(r) }]
  }
  if (it.type === 'clerk') {
    const c = await clerk(it.version)
    return [{ label: 'core:clerk-' + it.version, r: brief(c) }]
  }
  if (it.type === 'core-merge') {
    const m = await fable(leadCore(NOTE + '\n\n' + it.task), { label: 'core:merge-' + it.version, phase: 'Core', schema: SUMMARY })
    const c = await clerk(it.version)
    return [{ label: 'core:merge-' + it.version, r: brief(m) }, { label: 'core:clerk-' + it.version, r: brief(c) }]
  }
  if (it.type === 'core-slot') {
    const h = { wt: ROOT + '/wt/core-s' + it.slot, branch: 'core/s' + it.slot, journal: 'tracks/core/JOURNAL-' + it.key + '.md', task: 'SOURCE ITEM ' + it.key + ':\n' + it.task }
    const runS = it.fable === false ? ((p, o) => agent(p, Object.assign({}, OPUS, o))) : fable
    const r = await runS(solo(h, NOTE + '\n\nYour worktree is the spare slot ' + h.wt + ' (branch ' + h.branch + '). First: git merge --no-edit main (it holds the newest release), then rename the branch to core/' + it.key + ' (git branch -m core/' + it.key + ') unless that is already done, and work there. When your tests pass, publish the executables under ' + ROOT + '/scratch/core/exe/core_' + it.key + '/ (athena_gpu, athena_cpu, COMMIT, SHA256SUMS, READY with every new option and one example input, what is tested and what is not), write the interface text under tracks/core/interfaces/, commit and push (git push -u origin core/' + it.key + ').\n\n'), { label: 'core:' + it.key, phase: 'Core', schema: SUMMARY })
    return [{ label: 'core:' + it.key, r: brief(r) }]
  }
  if (it.type === 'core-task') {
    const p = leadCore(NOTE + '\n\n' + it.task)
    const o = { label: 'core:' + it.key, phase: 'Core', schema: SUMMARY }
    const r = it.fable ? await fable(p, o) : await agent(p, Object.assign({}, OPUS, o))
    return [{ label: 'core:' + it.key, r: brief(r) }]
  }
  return [{ label: 'unknown item', r: { status: 'skipped' } }]
}
const STAGES = __STAGES__
let res = []
if (STAGES) { for (const st of STAGES) { res = res.concat(await parallel(st.map(i => () => one(ITEMS[i])))) } }
else { res = await parallel(ITEMS.map(it => () => one(it))) }
const out = []
res.filter(Boolean).forEach(x => x.forEach(y => out.push(y)))
return out
''')
CAPNOTE = "QUEUE CAP, set by the user (coord/DECISIONS/0033; it may not yet be in the CLAUDE.md your session was given): at most FIVE jobs of this account may be in the Slurm queue at once, pending, held and running together, over all owners. Card runs reach Slurm by one route only, the shared queue: run git merge --no-edit main first, then from your worktree harness/bin/nrpic-queue add --label <label> [--after <label>] [--priority N] -- <the arguments you would give nrpic-run submit> (or --cmd '<one command that submits at most one job>' for a wrapper that continues a cut chain from its restart file); harness/bin/nrpic-queue list, status, show <id>. A dispatcher submits the next waiting run when fewer than five jobs are queued; priority 2 for a run a gate package waits for, 5 otherwise. nrpic-run submit with a card launcher is refused outside the dispatcher; never use sbatch or the scripts directly, never jobs held behind one another, and start no sequencer. Do not wait for queued runs: name them in HANDOFF.md with their queue ids (harness/RULES.md, section 'Shared card queue'). "
body = body.replace('const NOTE = "', 'const NOTE = "' + json.dumps(CAPNOTE)[1:-1], 1)
body = body.replace('__STAGES__', json.dumps(spec.get('stages')))
open(sys.argv[2], 'w').write(meta + pre + body)
print(len(items), 'items ->', sys.argv[2], len(meta + pre + body), 'bytes')
