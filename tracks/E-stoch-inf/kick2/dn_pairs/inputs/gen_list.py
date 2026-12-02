#!/usr/bin/env python3
"""Write the run list of kick2/dn_pairs (JOURNAL.md entry 1): the G3 inflection deck at 32^3 with the band
|n| <= 8 (nmax2 = 64, k_max = N dk / 4 as the 128^3 deck of G3), seeds 20262000 + i (the seeds of the G3 pairs),
both signs of the mode amplitudes (noise_mode_scale = +-1, the G3 amplitude), each with the option
noise_kick_consistent on (deck usr_prod_k2.athinput) and absent (the G3 deck itself), one executable
(core_kick-order2b/athena_cpu). Dumps at t = 0, tlim/4, ..., tlim (5 dumps, metric on, constraint fields off as in
G3), no restart output. Order: seed by seed, so that complete seeds finish first.

    python3 tracks/E-stoch-inf/kick2/dn_pairs/inputs/gen_list.py NSEEDS > tracks/E-stoch-inf/kick2/dn_pairs/inputs/pairs32.list
"""
import sys

TLIM = 10.437508874065651
OFF = "tracks/E-stoch-inf/g2prod/inputs/usr_prod.athinput"
ON = "tracks/E-stoch-inf/kick2/dn_pairs/inputs/usr_prod_k2.athinput"
MODES = "/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/usr/inputs/modes_usr_n64.txt"
N = 32
COMMON = (f"mesh/nx1={N} mesh/nx2={N} mesh/nx3={N} meshblock/nx1={N} meshblock/nx2={N} meshblock/nx3={N} "
          f"scalar_field/noise_nmax2=64 scalar_field/noise_mode_file={MODES} "
          f"scalar_field/dump_dt={TLIM / 4!r} output1/dt=100.0 scalar_field/dump_constraints=false")

nseeds = int(sys.argv[1])
print(f"# kick2/dn_pairs: {nseeds} seeds x (s = +1, -1) x (option on, off) at 32^3, nmax2 = 64; written by gen_list.py")
print("# <name> <deck> [overrides]; name = <o|f><p|m><seed index>, o = option on, f = option absent (off)")
for i in range(nseeds):
    for opt, deck in (("o", ON), ("f", OFF)):
        for sg, s in (("p", "1.0"), ("m", "-1.0")):
            print(f"{opt}{sg}{i:03d} {deck} {COMMON} scalar_field/noise_mode_scale={s} job/rng_seed={20262000 + i}")
