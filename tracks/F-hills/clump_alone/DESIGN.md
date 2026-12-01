# Clump alone (G2 plan item 4.4; checklist C8): design draft of batch 46, no run yet

Criterion (SCOPE.md l. 135-136, brief l. 818): the numerical relaxation time of an isolated
collisionless clump is at least ten times the passage time, measured on the clump alone.
Passage time of P1b: about 200 M_BH (PLAN section 3 item 3) [JUDGEMENT].

## What exists (read, not run here)

- Core's equilibrium cluster: the monoenergetic model y_c = 0.819 (compactness M/R = 0.100), mass
  scaled by `mass`, particles and tables from `problems/ic/make_ic.py boosted --cluster ...` (at
  rest with comp0_p1..3 = 0); deck `problems/st/st_cluster.athinput` (cells M/2 over the cluster,
  domain [-1024, 1024]^3, 16^3 MeshBlocks, static refinement, cfl 0.25, shift_eta 2, tlim 300)
  [coord/INTERFACES/moving_clusters.md section 7; problems/clump/cluster_moving.athinput header].
- Tests of core: profile kept within 2.6 and 4.9 per cent for 50 cluster masses at v = 0.1 and
  0.3, within 1.2 per cent of the cluster at rest with shift_eta 0.1 (TC, TF); a binary of two
  clusters for 250 cluster masses, profiles within 11 per cent (TE, 0.37 card-hours, 1408
  MeshBlocks). Not run by anyone: 200 M_BH in clump units [moving_clusters.md section 7].

## Design (to be checked before any run)

- Scale: the Einstein-Vlasov system has no scale; a clump of mass m_c = 0.125 M_BH (a member of
  P1b) for 200 M_BH is the cluster of mass 1 for 1600 cluster masses. Run the cluster of mass 1,
  tlim 1600 (and a relaxation estimate from the trend, since 10 passage times = 16000 masses is
  not affordable directly) [JUDGEMENT].
- Resolution: the passage mesh puts cells m/12 and m/16 near the members (punctures); a clump has
  no horizon, its radius is 10 m_c at compactness 0.1, so cells of R_c/16 to R_c/32 (SCOPE section
  7 cost table) are m_c/1.6 to m_c/3.2; st_cluster's M/2 is R_c/20. Two meshes (M/2, M/4) for the
  difference; particles 1e4 (the first paper's sample) and 1e5 for the particle leg.
- Gauge: shift_eta 0.1 per cluster mass for a clump (2 per M_BH scaled to the clump) as TF found;
  the deck names the finder grid (no horizon expected; finder off) and `<z4c> dt_gauge = 0.9`.
- Readings: central density and Lagrangian radii (10, 50, 90 per cent of the mass) against time;
  relaxation time defined as the time over which the 10-per-cent radius drifts by 10 per cent,
  extrapolated from the measured drift rate; prediction to be written before the run.
- Release: core-v0.10 card build (no partner of an older release in this comparison).
- Cost [JUDGEMENT from TE: 0.37 card-hours for 250 masses at 1408 MeshBlocks]: one cluster at
  about 400 MeshBlocks for 1600 masses, about 0.7 card-hours at M/2, about 4 at M/4.

## Open before the deck

1. Whether Track C's long runs of the y_c = 0.819 cluster (its G2 stability sequence) already
   measure a drift rate at 1e4 particles that answers the criterion; read them first.
2. The Roche constraint R_c < 0.38 a_b (SCOPE l. 44-46, TO VERIFY) at a_b = 5 M_BH: R_c = 1.25 M_BH
   for m_c = 0.125 at compactness 0.1 fits (0.38 x 5 = 1.9).
