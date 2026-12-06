#!/usr/bin/env python3
"""future/delta (Track E): the run lists of programs P1 and P4 (coord/PLAN-cluster-stochastic-inflation.md section 4)
for NCSA Delta, in the list format of scripts/gpu_batch.sh (`<name> <deck> [overrides]`, paths relative to the
repository root, where gpu_batch.sh runs). PLAN.md of this directory says what each set is for and predicts it.

    gen_lists.py OUTDIR --root ROOT [--p4-per-list 336]

ROOT is the absolute path of the clone on the machine that runs the lists (on Delta under /work/hdd); it is used only
for the mode file, which AthenaK opens by the path it is given (the decks carry anta's path and are overridden here).
Writes OUTDIR/p1_192_one_a.list, p1_192_one_b.list, p1_192_two_a.list, p1_192_two_b.list (48 members each),
p1_256_one.list, p1_256_two.list (16 each), p4_00.list .. p4_29.list (336 each, 10080 in all), and OUTDIR/lists.json.

Band rule (decision 0090 item 2; PLAN.md section 3, JOURNAL.md entry 4, batch 78): every P1 member quotes constraints
and second-order quantities, so its band |n| <= 32 must lie at or below 3/8 of Nyquist (|n| <= 3N/16): the first P1
set moved from 128^3 (32/64 = 0.50) to 192^3 (32/96 = 0.33); P1-256 (0.25) is unchanged; P4 (one-point statistics of
zeta, no constraint record) stays at 128^3. The 128^3 lists of batch 75 are no longer written.

Members:
  P1, 192^3: seeds 20262000 + i (i = 0..15, G3's first sixteen) x sign s = +1, -1 x draws one (pair) / two
             (independent) x consistent kick k / time / pi = 192; deck inputs/p1_base.athinput; each draws ensemble in
             two lists of eight seeds (a: i = 0..7, b: i = 8..15; 48 members, about 9.1 h at anta's speed).
  P1, 256^3: seeds i = 0..3 x s x draws x kick k / time = 32 (pi, which corresponds to no slicing, decision 0076
             item 2, is left to the 128^3 set); same deck.
  P4, 128^3: seeds i = 0..5039 x s = 10080 boxes (5040 sign pairs) on inputs/p4_base.athinput (the G3 deck, one
             draw per pair as in G3, first-order kicks, five dump variables).
Names: P1 <o|t><K|T|P><p|m><iii> (one/two draws, kick, sign, seed index); P4 <p|m><iiii>.
"""
import argparse
import json
import os

TLIM = 10.437508874065651
PKG = "tracks/E-stoch-inf/future/delta/inputs"
SEED0 = 20262000


def mesh(n):
    return " ".join(f"mesh/nx{k}={n} meshblock/nx{k}={n}" for k in (1, 2, 3))


def common(root, n):
    modes = os.path.join(root, "tracks/E-stoch-inf/usr/inputs/modes_usr_n1024.txt")
    return (f"{mesh(n)} scalar_field/noise_nmax2=1024 scalar_field/noise_mode_file={modes} "
            f"scalar_field/dump_dt={TLIM!r} scalar_field/dump_constraints=false")


def p1(root, n, seeds, kicks, draws):
    rows = []
    for i in seeds:
        for kick in kicks:
            for sg, s in (("p", "1.0"), ("m", "-1.0")):
                d = "o" if draws == "pair" else "t"
                rows.append(f"{d}{kick[0].upper()}{sg}{i:03d} {PKG}/p1_base.athinput {common(root, n)} "
                            f"scalar_field/noise_draws={draws} scalar_field/noise_kick_consistent={kick} "
                            f"scalar_field/noise_mode_scale={s} job/rng_seed={SEED0 + i}")
    return rows


def p4(root, seeds):
    rows = []
    for i in seeds:
        for sg, s in (("p", "1.0"), ("m", "-1.0")):
            rows.append(f"{sg}{i:04d} {PKG}/p4_base.athinput {common(root, 128)} "
                        f"scalar_field/noise_mode_scale={s} job/rng_seed={SEED0 + i}")
    return rows


def write(path, header, rows):
    with open(path, "w") as fp:
        for h in header:
            fp.write(f"# {h}\n")
        for r in rows:
            fp.write(r + "\n")
    return len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--root", required=True)
    ap.add_argument("--p4-per-list", type=int, default=336)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    info = {}
    hd = "future/delta/PLAN.md; predictions future/delta/JOURNAL.md entries 2 and 4; written by gen_lists.py --root " + a.root
    sets = ((192, range(0, 8), ("k", "time", "pi"), "p1_192", "_a"), (192, range(8, 16), ("k", "time", "pi"), "p1_192", "_b"),
            (256, range(4), ("k", "time"), "p1_256", ""))
    for n, seeds, kicks, tag, part in sets:
        for draws, dd in (("pair", "one"), ("independent", "two")):
            name = f"{tag}_{dd}{part}.list"
            info[name] = write(os.path.join(a.out, name),
                               [f"P1 {n}^3, {dd} draw(s) per pair, kicks {'/'.join(kicks)}, seeds {SEED0}+{seeds[0]}..{seeds[-1]}, both signs",
                                f"band |n| <= 32 = {32 / (n // 2):.3f} of Nyquist (decision 0090 item 2: at most 0.375)", hd],
                               p1(a.root, n, seeds, kicks, draws))
    npairs = 5040
    per = a.p4_per_list // 2
    for j in range(npairs // per):
        name = f"p4_{j:02d}.list"
        seeds = range(j * per, (j + 1) * per)
        info[name] = write(os.path.join(a.out, name),
                           [f"P4 128^3 G3 deck, sign pairs, seeds {SEED0}+{seeds[0]}..{seeds[-1]}",
                            "band |n| <= 32 = 0.500 of Nyquist: one-point statistics of zeta only, no constraint record "
                            "(dump_constraints=false); decision 0090 item 2 does not touch it (PLAN.md section 4)", hd],
                           p4(a.root, seeds))
    json.dump(dict(root=a.root, counts=info, total_p1=sum(v for k, v in info.items() if k.startswith("p1")),
                   total_p4=sum(v for k, v in info.items() if k.startswith("p4"))),
              open(os.path.join(a.out, "lists.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in info.items() if not k.startswith("p4_") or k in ("p4_00.list", "p4_29.list")}))


if __name__ == "__main__":
    main()
