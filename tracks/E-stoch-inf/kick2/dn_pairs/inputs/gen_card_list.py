#!/usr/bin/env python3
"""PROPOSED card list of the 128^3 paired set (CARDS.md; not entered by this helper): the G3 run line of
g3/inputs/gen_lists.py (128^3, nmax2 = 1024, modes_usr_n1024, s = +-1, seeds 20262000 + i, dumps at t = 0 and
tlim, constraint fields off) on the lean decks card128_on/off.athinput (no restart output, dump_vars of the 11
fields R^NR and zeta need), option on and absent, for seeds i0 .. i0 + n - 1. Same seeds as G3's pairs, so that the
off members can also be compared with G3's own members (release card build core-v0.7) cell by cell.

    python3 tracks/E-stoch-inf/kick2/dn_pairs/inputs/gen_card_list.py N [I0] > tracks/E-stoch-inf/kick2/dn_pairs/inputs/card128.list
"""
import sys

TLIM = 10.437508874065651
D = "tracks/E-stoch-inf/kick2/dn_pairs/inputs"
MODES = "/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/usr/inputs/modes_usr_n1024.txt"
COMMON = ("mesh/nx1=128 mesh/nx2=128 mesh/nx3=128 meshblock/nx1=128 meshblock/nx2=128 meshblock/nx3=128 "
          f"scalar_field/noise_nmax2=1024 scalar_field/noise_mode_file={MODES} "
          f"scalar_field/dump_dt={TLIM!r} scalar_field/dump_constraints=false")

n = int(sys.argv[1])
i0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
print(f"# kick2/dn_pairs PROPOSED 128^3 paired set: seeds {i0}..{i0 + n - 1} x (s = +1, -1) x (option on, absent), "
      f"{4 * n} members; written by gen_card_list.py; executable core_kick-order2b/athena_gpu (card check q0156 first)")
for i in range(i0, i0 + n):
    for opt in ("on", "off"):
        for sg, s in (("p", "1.0"), ("m", "-1.0")):
            print(f"{'o' if opt == 'on' else 'f'}{sg}{i:03d} {D}/card128_{opt}.athinput {COMMON} "
                  f"scalar_field/noise_mode_scale={s} job/rng_seed={20262000 + i}")
