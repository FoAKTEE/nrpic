# Arguments of the M1 screen at P_max = 1e-2 (JOURNAL entries 6, 8): stratum variable s' of --proxy 64,32,
# seeds 2e13 .. 2e13 + nseed - 1, chunks of 2^17, records kept above 4.5 (either tail).
# M1_DECK is the 128^3 deck of the main checkout (the members run it; its mode file path is relative to the
# repository root, so screen.py gets the shell factor explicitly).
M1_DECK=/work/hdd/bfvt/hwang57/nrpic/tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p1e-2_n128.athinput
M1_SETUP="--deck $M1_DECK --mode-file /work/hdd/bfvt/hwang57/nrpic/wt/pbh-screen/tracks/orch/delta/pbh/screen/inputs/m1_p1e-2_n128_Nf.modes --sign -1 --kernel gbar --r0 0.7225"
SCREEN_OUT=/work/hdd/bfvt/hwang57/nrpic/scratch/orch/pbh-screen/m1_p1e-2_proxy64_32
SCREEN_ARGS="$M1_SETUP --proxy 64,32 --seed0 20000000000000 --nseed ${M1_NSEED:-104857600} --chunk 131072 --keep-above 4.5"
