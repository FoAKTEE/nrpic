#!/bin/bash
# Gap G-A (JOURNAL entry 1): paper B's Figs. 2-6 at backreaction level 2 from the pass of pass_l2.sh,
# with repro/figs' figure scripts unchanged, then the comparison with level 0 (compare_l2.py).
# Usage (inside nrpic-run): make_l2_figs.sh PASSRUN_DIR
set -eu
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
P="${1:?pass run directory}"
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
F=$WT/tracks/E-stoch-inf/repro/figs/figures
G=$WT/tracks/E-stoch-inf/repro/gaps/scripts
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
python3 $F/fig_contrasts.py --pass $P/AL2S --pass $P/AL2Sc --case sr --name fig2_l2_sr_contrast \
  --out "$OUT" --title "Quadratic, AL2S (256^3, level 2)"
python3 $F/fig_contrasts.py --pass $P/AL2U --case usr --name fig4_l2_usr_contrast \
  --out "$OUT" --title "Inflection, AL2U (256^3, level 2)"
python3 $F/fig_spectra.py --pass $P/AL2S --pass $P/AL2Sc --case sr --kind R --name fig3_l2_sr_spec \
  --out "$OUT" --title "Quadratic, AL2S (level 2)"
python3 $F/fig_spectra.py --pass $P/AL2U --case usr --kind R --name fig5_l2_usr_spec \
  --out "$OUT" --title "Inflection, AL2U (level 2)"
python3 $F/fig_spectra.py --pass $P/AL2S --pass $P/AL2Sc --case sr --kind K --name fig6a_l2_sr_Kspec \
  --out "$OUT" --title "Quadratic, AL2S (level 2)"
python3 $F/fig_spectra.py --pass $P/AL2U --case usr --kind K --name fig6b_l2_usr_Kspec \
  --out "$OUT" --targets 0,0.7,1.4,2.1,2.8,3.5,5.5,8.0 --title "Inflection, AL2U (level 2)"
python3 $G/compare_l2.py --pass "$P" --l2figs "$OUT" --out "$OUT"
echo "figures done"
