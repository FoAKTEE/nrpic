"""Shared pieces of the tests of source item C2 (<z4c_amr> method = lapse_ratio).

The prescribed lapse of the tests, the NRCOSMO1 writer, the reader of the criterion's
verbose lines, and an emulation of what the adaptive driver of AthenaK does with a set of
flags (mesh_refinement.cpp: CheckForRefinement, UpdateMeshBlockTree; meshblock_tree.cpp:
Refine, AddNode, Derefine), written from the source and independent of the criterion's
code.  Journal: tracks/core/JOURNAL-delta-c2.md.
"""
import itertools
import re
import struct

import numpy as np


def lapse_dip(x, y, z, box, amp, sigma, centre):
    """alpha = 1 - amp * sum over the 27 nearest images of exp(-r^2 / (2 sigma^2)).
    x, y, z broadcastable arrays; box = (x1min, x1max) of the cubic periodic box."""
    length = box[1] - box[0]
    g = 0.0
    for sx, sy, sz in itertools.product((-1.0, 0.0, 1.0), repeat=3):
        r2 = ((x - centre[0] - sx*length)**2 + (y - centre[1] - sy*length)**2
              + (z - centre[2] - sz*length)**2)
        g = g + np.exp(-r2/(2.0*sigma**2))
    return 1.0 - amp*g


def centres(n, box):
    d = (box[1] - box[0])/n
    return box[0] + (np.arange(n) + 0.5)*d


def write_nrcosmo1(path, psi, trk, alpha, ahat):
    """8 bytes NRCOSMO1, 3 int64, 9 arrays (psi, K, alpha, Ahat xx xy xz yy yz zz) of
    n3*n2*n1 doubles, first index fastest (as cosmo/ic/nrp_io.py write_fields)."""
    n1, n2, n3 = psi.shape
    with open(path, "wb") as f:
        f.write(b"NRCOSMO1")
        f.write(struct.pack("qqq", n1, n2, n3))
        for a in [psi, trk, alpha] + list(ahat):
            np.asarray(a, dtype=np.float64).ravel(order="F").tofile(f)


# ---------------------------------------------------------------- the criterion's log
BLOCK = re.compile(r"^Z4c_AMR lapse_ratio block: cycle (\d+) gid (\d+) level (\d+) "
                   r"lx (\d+) (\d+) (\d+) ratio (\S+) flag (-?\d+)")
CHECK = re.compile(r"^Z4c_AMR lapse_ratio: cycle (\d+) time (\S+) blocks (\d+) mean (\S+) "
                   r"min_ratio (\S+) flagged \+(\d+) -(\d+)")


def read_log(path):
    """checks[cycle] = dict(time, nmb, mean, min_ratio, nup, ndown, blocks), with
    blocks = {(level, lx1, lx2, lx3): (ratio, flag)} when the log has verbose = 2.
    Numbers are kept as the strings of the log too (key 'text': the lines themselves)."""
    checks = {}
    pend = {}
    with open(path, errors="replace") as f:
        for line in f:
            m = BLOCK.match(line)
            if m:
                c = int(m.group(1))
                pend.setdefault(c, {})[tuple(int(m.group(i)) for i in (3, 4, 5, 6))] = (
                    float(m.group(7)), int(m.group(8)))
                pend.setdefault(("text", c), []).append(line.rstrip("\n"))
                continue
            m = CHECK.match(line)
            if m:
                c = int(m.group(1))
                checks[c] = dict(time=float(m.group(2)), nmb=int(m.group(3)),
                                 mean=float(m.group(4)), min_ratio=float(m.group(5)),
                                 nup=int(m.group(6)), ndown=int(m.group(7)),
                                 blocks=pend.pop(c, {}),
                                 text=pend.pop(("text", c), []) + [line.rstrip("\n")])
    return checks


# ------------------------------------------------- the adaptive driver, from its source
class Tree:
    """Leaves of the block tree of a cubic periodic mesh with nroot root blocks a side.
    leaves[(level, i, j, k)] = cycles since the block last changed (ncyc_since_ref)."""

    def __init__(self, nroot):
        self.nroot = nroot
        self.leaves = {(0, i, j, k): 0 for k in range(nroot) for j in range(nroot)
                       for i in range(nroot)}

    def covering(self, lev, i, j, k):
        """the leaf that covers node (lev, i, j, k), or None if that node is refined"""
        for l in range(lev, -1, -1):
            s = lev - l
            key = (l, i >> s, j >> s, k >> s)
            if key in self.leaves:
                return key
        return None

    def neighbours(self, lev, i, j, k):
        n = self.nroot << lev
        for dk, dj, di in itertools.product((-1, 0, 1), repeat=3):
            if di == 0 and dj == 0 and dk == 0:
                continue
            yield (lev, (i + di) % n, (j + dj) % n, (k + dk) % n)

    def refine(self, key, changed):
        """MeshBlockTree::Refine: eight leaves, then every neighbour node of the same
        level must exist (AddNode refines the coarser leaf that covers it)."""
        if key not in self.leaves:
            return
        lev, i, j, k = key
        del self.leaves[key]
        for dk, dj, di in itertools.product((0, 1), repeat=3):
            c = (lev + 1, 2*i + di, 2*j + dj, 2*k + dk)
            self.leaves[c] = 0
            changed.add(c)
        for nb in self.neighbours(lev, i, j, k):
            self.add_node(nb, changed)

    def add_node(self, node, changed):
        lev, i, j, k = node
        while True:
            cov = self.covering(lev, i, j, k)
            if cov is None or cov[0] == lev:
                return
            self.refine(cov, changed)

    def is_internal(self, key):
        """node exists and has leaves below it"""
        lev, i, j, k = key
        return self.covering(lev, i, j, k) is None

    def derefine(self, parent, changed):
        """MeshBlockTree::Derefine: refused if a child of a neighbour node that touches
        the parent is itself refined; the eight children must be leaves."""
        lev, i, j, k = parent
        kids = [(lev + 1, 2*i + di, 2*j + dj, 2*k + dk)
                for dk, dj, di in itertools.product((0, 1), repeat=3)]
        if any(c not in self.leaves for c in kids):
            return False
        n = self.nroot << lev
        for dk, dj, di in itertools.product((-1, 0, 1), repeat=3):
            nb = (lev, (i + di) % n, (j + dj) % n, (k + dk) % n)
            if nb == parent or not self.is_internal(nb):
                continue
            rng = lambda o: (1,) if o == -1 else ((0,) if o == 1 else (0, 1))
            for lk, lj, li in itertools.product(rng(dk), rng(dj), rng(di)):
                child = (lev + 1, 2*nb[1] + li, 2*nb[2] + lj, 2*nb[3] + lk)
                if self.is_internal(child):
                    return False
        for c in kids:
            del self.leaves[c]
        self.leaves[parent] = 0
        changed.add(parent)
        return True

    def step(self, flags, max_level, interval):
        """one call of the adaptive driver on a check cycle.  flags[leaf] in (1, 0, -1)
        as the criterion gives them.  Returns (refined, derefined parents)."""
        act = {}
        for key, f in flags.items():
            lev = key[0]
            if lev == max_level and f > 0:
                f = 0
            if lev == 0 and f < 0:
                f = 0
            if self.leaves[key] < interval:
                f = 0
            act[key] = f
        ref = [k for k, f in act.items() if f > 0]
        der = [k for k, f in act.items() if f < 0]
        parents = []
        if len(der) >= 8:
            dset = set(der)
            for (lev, i, j, k) in der:
                if (i & 1) or (j & 1) or (k & 1):
                    continue
                sib = [(lev, i + di, j + dj, k + dk)
                       for dk, dj, di in itertools.product((0, 1), repeat=3)]
                if all(s in dset for s in sib):
                    parents.append((lev - 1, i >> 1, j >> 1, k >> 1))
        changed = set()
        for key in ref:
            self.refine(key, changed)
        done = []
        for p in sorted(parents, key=lambda p: -p[0]):
            if self.derefine(p, changed):
                done.append(p)
        return ref, done

    def tick(self):
        for key in self.leaves:
            self.leaves[key] += 1


def flag_of(level, ratio, ladder, hyst):
    """the rule of the interface text, written from the text and not from the source"""
    nl = len(ladder)
    if ratio != ratio:
        return 0
    if level < nl and ratio < ladder[level]:
        return 1
    if level == 0:
        return 0
    if level <= nl and not ratio > (1.0 + hyst)*ladder[level - 1]:
        return 0
    return -1
