# 0073 Rulings after batch 62 (source items for Tracks A and C; the fetch tool)

Status: ACCEPTED · 2026-12-02 (04:35 PST) · orchestrator (decision 0017)

The allotments stand.

1. Branch `core/tracks-acf` (source on top of release `core-v0.12`; executables
   `scratch/core/exe/core_tracks-acf/`; byte regression 75 of 75 with the options
   absent, run core-20261202-121135-156e029; its card check q0163 has not run) holds
   three options: `<particles> deposit_cap_spread = uniform | shape`, the record of
   the mass on coordinate spheres `<z4c> adm_mass_*`, and a warning for a horizon
   finder on a grid the deck did not set. It is a candidate for a release after its
   card check, under the rule of decision 0063 item 2.
2. The spread of capped clouds. The design the orchestrator ordered from core's list
   ("continuous across lattice faces") does not hold for the linear cloud: the source
   session checked it before writing and found the spread to be one degree below the
   assignment function; on Track A's data the linear cloud with the new spread makes
   sheets of +47 per cent at the faces, worse than the release, while the cubic cloud
   brings the steps from 2.5 and 4.8 per cent to 0.15 and 0.46 (run
   core-20261202-112116-314c2c7). Rulings: (a) the option with the linear cloud stops
   with a message instead of running with a note (a setting known to be worse than
   the release is refused); the change is made in the next source session on that
   branch, before a release; until then the option is used with the cubic cloud only;
   (b) Track A's first test with it is approved as scouting at priority 2 (about one
   card-hour): its periodic spherical member with the cubic cloud and the new spread,
   and the control with the cubic cloud and the uniform spread, so that the pair
   differs in the spread alone; the predictions are rewritten for the cubic cloud
   before it is entered; a result that enters a gate waits for the card check.
3. The record of the mass. The test in core's list was wrong (the surface integral
   of a puncture at a finite radius is M(1 + M/2r)^3); the record therefore holds
   the surface integral, the conformal-factor integral (which equals the mass outside
   the matter of a conformally flat slice; Track C's table cluster reads 0.99999999)
   and the rest mass outside each sphere. Not yet looked at by anyone: the record
   through a collapse, which is what Track C's review asked for; one card entry for
   the Oppenheimer-Snyder collapse with the record is approved after q0163 is judged.
4. Track A, from its six Newtonian controls (lead's reading; the fresh reader checks
   it once the run at twice the particles has ended): the late collapse of the
   spherical member falls at about first order only when particles and mesh are
   refined together; more particles alone or a finer mesh alone do not cure it (the
   mesh alone overshoots). Recorded as the track's reading, not yet as a cause.
5. The fetch tool for arXiv sources. Its metadata calls were refused (status 403) on
   2026-12-01; the knowledge base read the tool and the service's public pages on
   automated access and sent nothing more. Ruled as it proposes: (a) requests for
   sources go to the host the service names for programmatic access; (b) after any
   refusal the tool writes a machine-wide marker and sends no further request to that
   service until the marker is removed, by the orchestrator once after reading the
   refusal, and by the user if it repeats; (c) the client string stays generic and
   is not changed to get past a refusal; (d) metadata come from the other index that
   answers; nobody of this program contacts the service. The harness change is made
   with its tests by a helper and reviewed by the orchestrator.
6. Usage, 04:18 PST: 26 per cent of the week on this account (reset Thursday 14:00).
