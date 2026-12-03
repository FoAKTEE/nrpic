#!/usr/bin/env python3
"""Block-count model of the OS deck (problems/os/os_amr.athinput) with the 2:1 rule of
AthenaK's MeshBlockTree::Refine (athenak/src/mesh/meshblock_tree.cpp): refining a block at
level L first refines every coarser leaf among its 26 neighbours at level L (recursively).
The radius rule is the one of Z4c_AMR::RefineRadii (z4c_amr.cpp): a block is flagged while its
level < reflevel and the smallest corner radius < rad. One level per regrid. The Loehner
criterion is not modelled beyond the centre (the n26 history: one central level per regrid).
Batch 60, G2 item C2: the first model (make_c2c.sh) had neither the neighbour rule nor the
regrid sequence and predicted 624 blocks for h7; the card run refused 1632 (q0131).
usage: blocks_model2.py <out.json>
"""
import itertools, json, math, sys

L0 = 155.03721050993067     # half-width of the root grid (deck)
NROOT = 4                   # root grid 4 x 4 x 4 blocks
W0 = 2 * L0 / NROOT


def bounds(loc):
    lev, i, j, k = loc
    w = W0 / 2**lev
    return [(-L0 + i * w, -L0 + (i + 1) * w), (-L0 + j * w, -L0 + (j + 1) * w),
            (-L0 + k * w, -L0 + (k + 1) * w)]


class Tree:
    def __init__(self):
        self.leaves = set((0, i, j, k) for i, j, k in itertools.product(range(NROOT), repeat=3))

    def leaf_covering(self, lev, i, j, k):
        # the leaf that contains the location (lev, i, j, k), or None if finer leaves are there
        for l in range(lev, -1, -1):
            s = lev - l
            c = (l, i >> s, j >> s, k >> s)
            if c in self.leaves:
                return c
        return None

    def refine(self, loc):
        if loc not in self.leaves:
            return
        lev, i, j, k = loc
        n = NROOT * 2**lev
        for di, dj, dk in itertools.product((-1, 0, 1), repeat=3):
            if di == dj == dk == 0:
                continue
            a, b, c = i + di, j + dj, k + dk
            if not (0 <= a < n and 0 <= b < n and 0 <= c < n):
                continue          # outflow faces: no neighbour
            nb = self.leaf_covering(lev, a, b, c)
            if nb is not None and nb[0] < lev:
                self.refine(nb)
        self.leaves.discard(loc)
        for a, b, c in itertools.product((0, 1), repeat=3):
            self.leaves.add((lev + 1, 2 * i + a, 2 * j + b, 2 * k + c))

    def count(self):
        out = {}
        for l, *_ in self.leaves:
            out[l] = out.get(l, 0) + 1
        return dict(sorted(out.items()))


def overlaps(loc, box):
    return all(lo < bhi and hi > blo for (lo, hi), (blo, bhi) in zip(bounds(loc), box))


def rmin_corner(loc):
    b = bounds(loc)
    return min(math.sqrt(x * x + y * y + z * z) for x in b[0] for y in b[1] for z in b[2])


def initial_tree():
    # static region of the deck: level 4 over [-6, 6]^3
    t = Tree()
    box = [(-6.0, 6.0)] * 3
    for lev in range(4):
        for loc in sorted(l for l in t.leaves if l[0] == lev and overlaps(l, box)):
            t.refine(loc)
    return t


def regrids(rules, nmax, centre_level):
    t = initial_tree()
    seq = [t.count()]
    for _ in range(nmax):
        flag = []
        for loc in t.leaves:
            r = rmin_corner(loc)
            target = max([lv for rad, lv in rules if r < rad] + [centre_level if r == 0 else -1])
            if loc[0] < target:
                flag.append(loc)
        if not flag:
            break
        for loc in sorted(flag):
            t.refine(loc)
        seq.append(t.count())
    return seq


def main():
    res = {}
    for name, rules, cl in (("n26 (centre to level 7)", [], 7),
                            ("l9 (centre to level 8)", [], 8),
                            ("h7 (r<1.35 to level 7)", [(1.35, 7)], 7),
                            ("h8 (r<1.35 to level 8)", [(1.35, 8)], 8),
                            ("h7b (r<0.70 to level 7)", [(0.70, 7)], 7),
                            ("h7c (r<1.30 to level 7)", [(1.30, 7)], 7)):
        seq = regrids(rules, 10, cl)
        res[name] = [{"total": sum(c.values()), "levels": c} for c in seq]
        print(name, " -> ".join(str(sum(c.values())) for c in seq), "final", seq[-1])
    with open(sys.argv[1], "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
