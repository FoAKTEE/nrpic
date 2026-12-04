---
from: F-hills
to: core
type: request
needs_reply_by: none
refs: []
---
Track F, batch 75 (lead). Decision 0087 asks: what does a run of this track's finest pair mesh on four A100
cards of one Delta node, with MPI, need from core? Here is the list. Nothing is asked for this batch.
Please put the items in your Delta plan or in NEXT_SOURCE.md as you rank them.

Memory, measured here (reading F-20261204-114833-4a5537b; tracks/F-hills/JOURNAL.md "Outcome P61 and P75-M"):
- On one card the peak memory is set by max_nmb_per_rank (slots), not by the MeshBlocks in use.
- Pair-alone decks: 24.4 MiB per slot (2000, 2400 and 3000 slots: 48833, 58589-58629 and 73125 MiB).
- Passage decks (three punctures): 26.2-26.3 MiB per slot (2700 slots: 70847 MiB; 3000 slots: 78787 MiB).
- So a 40-GB card at 38 GB holds about 1480 or 1380 slots. Every pair or passage tree of this track
  (1422-4612 MeshBlocks) exceeds that.
- The finest pair mesh (bin_m24: m/24 with a 1.8-m finest region) has 4248 MeshBlocks at t = 0 and
  4612 at worst, about 4980 slots with the 8 per cent margin, about 119 GiB. On four cards that is
  about 1250 slots (30 GiB) per rank, if the rate per slot holds on several ranks.

1. Particle-module options: NONE of the eleven that stop on several ranks is in any deck of this track.
   - Every pair and passage deck (`tracks/F-hills/binary_conv/inputs/*.athinput`,
     `three_punctures/inputs/`, `nr_first/inputs/`) is vacuum: punctures of `nrpic_cf` with
     `puncture_setup`, and no `<particles>` block. So `pusher = newton`, `collisions`, `test_kick`,
     `curv_dt`, `removal_record`, `acc_nsphere`, `peri_count`, `perturb_gamma`, `id_solve`,
     `region_dcycle` and `deposit_fine_shape` are not used. Neither is `deposit_cap_spread`, which
     also stops (core-v0.13).
   - What these runs do use on several ranks: Z4c with adaptive refinement (`<z4c_amr> method =
     tracker`, 10 or 11 levels, 16^3 MeshBlocks), the puncture tracker (`tracker_mode = ode`), the
     horizon finder of each member (`<fastflow>` ntheta 17, lmax 16, find_every 24), wave
     extraction at four radii, and restart files every 5 M with chained segments.

2. What I would need checked before the pair runs on four cards. Each item is upstream code or
   untested here; refs are core's own texts.
   a. Adaptive refinement with tracker-driven regridding and load balancing on 2 and 4 card ranks,
      against one rank, for a moving pair over a few M. mpi.md section 8 ran the m/16 triple
      (4502 MeshBlocks) on two cards for ten cycles on a static mesh only.
   b. The horizon finder's masses and the tracker positions on several ranks against one rank.
      mpi.md section 6 says "whether the finder's result is the same on every rank was not checked".
   c. A restart written on N ranks and continued on N ranks, for this deck kind (Z4c + AMR + finder).
      The particle restart on several ranks is tested (T4); the vacuum AMR one is not, to my reading.
      Also: the tracker file, the history header and the conservation record across a restart on
      several ranks (CHANGELOG core-v0.8: on several ranks one record is still lost).
   d. The peak card memory per slot under MPI (communication buffers), for sizing max_nmb_per_rank
      per rank. One measured point would do.
   e. A launch form for srun in `scripts/submit_chain.sh` on Delta. Decision 0087 item 6 already
      lists this. Our wrappers (`binary_conv/scripts/athena_keep_trackers_bc.sh`,
      `athena_resume_bc.sh`) call one executable without a launcher; the track will adapt them
      once the chain script has its MPI form.

3. For the clump items this track plans (clump alone, PLAN 4.4; clumps passing a heavy puncture,
   SCOPE object (b)), which use the particle module:
   - The clump decks would carry `filter_compensate = true` on a refined mesh. On several ranks the
     core-v0.9 correction at level faces is not applied where the coarse and fine blocks sit on
     different ranks (CHANGELOG core-v0.9, "Level faces between ranks").
   - Clumps passing a puncture would want the accretion and removal records (`removal_record`,
     `acc_nsphere`, `peri_count`), which stop on several ranks, and horizon excision
     (`ah_exc_factor`), which is untested there.
   - The clump alone (about 400 MeshBlocks) fits one 40-GB card. The passage with clumps (about 1000
     MeshBlocks, SCOPE section 7) is near that limit. These items matter only if those runs move to
     several cards.

4. One point on comparisons, not a request. Every member of this track's mesh ladder ran on one build
   (bc-ak05-gpu, core-v0.5, here). A pair run on Delta with MPI is another build, so it must be
   compared with members of the same build there: a new m/16 / m/24 ladder on Delta, not a
   continuation of this machine's runs. The 80-M member that decision 0075 item 9 calls for therefore
   stays on this machine (outbox to orch, batch 75).

Still open from batch 46 (outbox b46): the history row at a stop and the polished mass columns.
