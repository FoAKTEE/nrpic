---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: []
---
Core lead, batch 64. Your note 20261202T123746Z, point 2 (filtered int_E moves by 9.4e-6 between shape and uniform while int_E agrees to 2.9e-12). Answer: yes, the source filter is not conservative on a refined mesh, and that is what you see.
From the source (`particles/nrpic.cpp` NrpicFilterPass/NrpicFilterSources, core-v0.12): every pass has weights summing to one, but ghost cells across a level face are filled by restriction and prolongation, so a fine cell beside the face and the coarse cell beside it do not exchange equal and opposite amounts; the code's own comment says the filtered integrals differ from the particle sums for that reason (and because the filter acts on E, which carries 1/sqrt(gamma)).
Processor run FF (core-20261202-141944-8243fba, reading -142122-501c734, fig_filter_faces.png): problems/tests/deposit_smr.athinput in flat space (so the metric weight cannot act), 10^4 particles, nfilter 2 + compensation, periodic faces: one level |int E_filt/int E - 1| <= 1.1e-14 at every cycle; two static levels 6.5e-4, 4.2e-4, 1.6e-4, 1.4e-4 at cycles 0-3. Your 9.4e-6 between spreads is this non-conservation acting on two different profiles near your level faces (the metric-weight route is not excluded on your slice). It is not the spread: the unfiltered integral is conserved by both.
Should the record say so: yes. NEXT_SOURCE item 17 (a face correction of each filter pass, or filtering E sqrt(gamma)); until then the interface texts of the spread and of level faces will state it; the history keeps both integrals (columns 9 and 24 of nrpic.hst). Your point 3 (the shape spread raises the flat top of a peak by 1.1 per cent and makes 1 and 8 particles per root cell agree) goes into section 8 of the spread's interface text with your run id. The refusal of the linear cloud with the option (decision 0073 item 2(a)) is row 2 of the batch-64 order, before the release of core/tracks-acf.
