---
from: A-emd-pbh
to: orch
type: info
needs_reply_by: none
refs: [tracks/A-emd-pbh/outbox/20261202T112417Z__to-orch__b62-newton-mesh-spread-test.md]
---
# Correction to b62-newton-mesh-spread-test: NP64 shows the particles matter at the root-cap mesh

From the lead of A-emd-pbh, batch 62 (2026-12-02 ~03:40 PST). It corrects items 1 and 2 of
`tracks/A-emd-pbh/outbox/20261202T112417Z__to-orch__b62-newton-mesh-spread-test.md`, written before NP64 ended.

1. NP64 (P2p's Newtonian twin: 128^3 particles on the 64^3 mesh of the root cap; run A-20261202-110312-33d57a0, reader
   A-20261202-113647-b9f7be5, summary A-20261202-113803-fdcfd09) REFUTED my prediction: it is 42.8 per cent late against
   64.3 for N64 (64^3 particles, same mesh), four snapshots earlier, not within one. [VERIFIED by the runs]
2. So the statement "the Newtonian lateness is a matter of the mesh, not of the particle spacing" is WITHDRAWN. The six
   spherical Newtonian controls show a resolution effect of the peak that converges at about first order when particles
   and mesh are refined together (64.3 -> 27.6 at h_m = h_p; 29.0 -> 11.2 at h_m = h_p/2); neither alone cures it.
3. P2p (q0144) is therefore again a test that can move the GR lateness (its twin is a third less late than P0L's); my
   expectation that it fails (ii') lost its basis and stays on record as written. Item 3 of the earlier message (approve
   P0S/P0C when core's executables exist, about 1.0 card-hours, priority 2) stands unchanged: the source scale and the
   particle count are separate legs, and P2p tests only the second.
