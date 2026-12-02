#!/usr/bin/env python3
"""Run list of the delta-N measurement of the item kick-family (journal entry 3): Track
E's list of kick2/dn_pairs (origin/track/E-stoch-inf at 0069a815a,
tracks/E-stoch-inf/kick2/dn_pairs/inputs/gen_list.py: the G3 inflection deck at 32^3, band
|n| <= 8, seeds 20262000 + i, both signs of the mode amplitudes, identical random numbers)
with the member as an override of the deck that has the option.

    python3 kf_dn_list.py MEMBERS SEEDS > list      e.g.  pi,time 0-3

A line: <member>/<o|f><p|m><seed index> <deck> <overrides>; the member "absent" uses the
deck without the option (name f...), every other the deck with it (name o...).  The decks
are copies of Track E's (inputs/usr_prod.athinput, inputs/usr_prod_k2.athinput).
"""
import sys

TLIM = 10.437508874065651
OFF = "tracks/core/analysis/kick_family/inputs/usr_prod.athinput"
ON = "tracks/core/analysis/kick_family/inputs/usr_prod_k2.athinput"
MODES = "/data/haiyangw/nrpic/wt/E-stoch-inf/tracks/E-stoch-inf/usr/inputs/modes_usr_n64.txt"
N = 32
COMMON = (f"mesh/nx1={N} mesh/nx2={N} mesh/nx3={N} meshblock/nx1={N} meshblock/nx2={N} "
          f"meshblock/nx3={N} scalar_field/noise_nmax2=64 scalar_field/noise_mode_file={MODES} "
          f"scalar_field/dump_dt={TLIM / 4!r} output1/dt=100.0 "
          f"scalar_field/dump_constraints=false")

members = sys.argv[1].split(",")
lo, hi = (int(x) for x in sys.argv[2].split("-"))
print(f"# kick-family delta-N pairs: members {members}, seeds {lo} to {hi}, 32^3, nmax2 = 64")
for i in range(lo, hi + 1):
    for mem in members:
        for sg, s in (("p", "1.0"), ("m", "-1.0")):
            if mem == "absent":
                print(f"absent/f{sg}{i:03d} {OFF} {COMMON} scalar_field/noise_mode_scale={s} "
                      f"job/rng_seed={20262000 + i}")
            else:
                print(f"{mem}/o{sg}{i:03d} {ON} {COMMON} scalar_field/noise_mode_scale={s} "
                      f"job/rng_seed={20262000 + i} scalar_field/noise_kick_consistent={mem}")
