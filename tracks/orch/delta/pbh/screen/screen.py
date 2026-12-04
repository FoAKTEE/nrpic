#!/usr/bin/env python
"""Exact strata by screening seeds, with no source change: DESIGN.md section 13.2.

For a deck (released code, `noise = mukhanov_sasaki`, `noise_draws = independent`) and a range of seeds:

    s(seed) = max over the N^3 cells of nu_x(draws(seed)),

nu_x the linear collective-variable field (3.1) at the translates of the conditioning centre by whole cells (cell
CORNERS with the code's convention, DESIGN section 14 item 4): the grid of `analysis/weights.py nu_field`. The
draws are the code's own (python/nrpic/rng.py is the twin of athenak/src/utils/rng.hpp).

Two routes to the same numbers:
  reference   `weights.draws_twin` + `weights.nu_field`, one seed at a time (numpy);
  batched     `fastdraws.py` (the twin's arithmetic as one numba kernel, processors or one card) + one real
              inverse FFT per batch (torch). Every `run` first compares the batched route with the reference on
              its own first, middle and last seed: the normals bit for bit, nu to 1e-11. It stops if they differ.

The shell table (a_q, b_q of `analysis/make_shift.py`) is built from a file with rows `n2 Re Im ...` of the
complex shell factor X_q: the deck's `noise_mode_file` (R_q at the slice, N*), or a `.modes` record of a run of
the deck (lockstep R_q at the time of that dump; zeta at N_f is MINUS it, `--sign -1`, DESIGN 3.2 [TO VERIFY,
test I2]). Because that sign is not verified, a record holds BOTH tails: smax = max nu and smin = max (-nu);
the screen of the other sign is the same file read the other way.

Records (numpy structured array, little endian), one per kept seed:
    seed u8 | smax f8 | smin f8 | s2max f4 | s2min f4 | imax i4 | imin i4
imax, imin: flat index (j0 N + j1) N + j2 of the cell, x = x_c + j h; s2max: the largest nu outside the cube of
half-width `sep` cells around the arg-max (the second-highest separated maximum), s2min alike for -nu.
A seed is kept if max(smax, smin) >= --keep-above. Every seed enters the histograms of smax and smin (bins of
0.01 from 0 to 12) and the sums of the exact checks (cells above 3, 4, 5; sum of nu^2), whatever is kept.

    screen.py run    --deck D [--mode-file F] [--sign S] [--kernel one|gbar --r0 R] --seed0 A --nseed N \\
                     --out DIR [--chunk C] [--batch B] [--keep-above T] [--device cpu|cuda] [--worker i/n]
    screen.py merge  DIR                     (sums the chunks; writes summary.json, hist.npz, records.npy)
    screen.py strata DIR --edges 4.0,4.5,... --members J [--tail max|min] [--bulk DIR2] --out FILE.json
    screen.py one    --deck D ... --seed S   (reference route for one seed: prints the record)

`run` is resumable: a chunk is a file `chunk_<first seed>_<count>.npz`, written under a temporary name and
renamed; finished chunks are skipped. `--worker i/n` takes the chunks with index = i mod n (one process per card).
"""
import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ANALYSIS = os.path.normpath(os.path.join(HERE, "..", "analysis"))
REPO_PY = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "python"))
for _p in (ANALYSIS, REPO_PY, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import make_shift as ms          # noqa: E402
import weights as wt             # noqa: E402

REC = np.dtype([("seed", "<u8"), ("smax", "<f8"), ("smin", "<f8"), ("s2max", "<f4"), ("s2min", "<f4"),
                ("imax", "<i4"), ("imin", "<i4")])
HIST_BIN = 0.01
HIST_N = 1200
CELL_LEVELS = (3.0, 4.0, 5.0)


# ------------------------------------------------------------------------------------------------ set-up
def read_deck(path, overrides=()):
    from nrpic import sf_tt2
    return sf_tt2.read_deck(path, overrides)


def sha256(path):
    with open(path, "rb") as fp:
        return hashlib.sha256(fp.read()).hexdigest()


def setup(deck, mode_file=None, sign=1.0, kernel="one", r0=None, sep=None, overrides=(), proxy=None):
    """Everything a screen needs from the deck and the shell-factor file: dict(n, n2, a_n, b_n, ngrid, ...)."""
    d = read_deck(deck, overrides)

    def get(block, key, default=None):
        v = d.get((block, key), default)
        if v is None:
            raise KeyError(f"<{block}> {key} not in {deck}")
        return v

    ngrid = int(get("mesh", "nx1"))
    if not (ngrid == int(get("mesh", "nx2")) == int(get("mesh", "nx3"))):
        raise ValueError("the mesh must be a cube")
    length = float(get("mesh", "x1max")) - float(get("mesh", "x1min"))
    if get("scalar_field", "noise") != "mukhanov_sasaki":
        raise ValueError("noise = mukhanov_sasaki required")
    if get("scalar_field", "noise_draws", "pair") != "independent":
        raise ValueError("noise_draws = independent required (DESIGN section 14 item 4)")
    nmax2 = int(get("scalar_field", "noise_nmax2"))
    scale = float(get("scalar_field", "noise_mode_scale", "1.0"))
    if mode_file is None:
        mode_file = get("scalar_field", "noise_mode_file")
        if not os.path.isabs(mode_file):
            mode_file = os.path.join(os.path.dirname(os.path.abspath(deck)), mode_file)
    rows = np.atleast_2d(np.loadtxt(mode_file))
    if kernel == "gbar" and r0 is None:
        raise ValueError("--r0 is required with the kernel gbar")
    x = float(sign) * scale * (rows[:, 1] + 1j * rows[:, 2])
    tab = ms.shift_table(rows[:, 0].astype(np.int64), x, length, 1.0 if r0 is None else r0, nmax2, kernel)
    n, n2 = ms.mode_set(nmax2)
    a_n, b_n = ms.per_mode(tab, n2)
    proxy_info = None
    if proxy:
        # the stratum variable of a large mesh (JOURNAL entry 6): nu restricted to the wave vectors with
        # |n|^2 <= Q (a_q, b_q of the FULL table, so the unit is still sigma of the full CV) on the sub-lattice
        # of G^3 mesh corners x_c + j (N/G) h. A function of the draws alone: strata of it are exact.
        pq, pg = (int(v) for v in str(proxy).split(","))
        if ngrid % pg or pq > nmax2:
            raise ValueError("proxy Q,G: G must divide the mesh and Q <= noise_nmax2")
        keep = n2 <= pq
        proxy_info = dict(q=pq, grid=pg, mesh=ngrid, nmax2_full=nmax2,
                          variance_fraction=float(np.sum(2.0 * (a_n[keep] ** 2 + b_n[keep] ** 2))))
        n, n2, a_n, b_n, ngrid, nmax2_band = n[keep], n2[keep], a_n[keep], b_n[keep], pg, pq
    else:
        nmax2_band = nmax2
    if 2 * int(np.abs(n).max()) >= ngrid:
        raise ValueError("the mesh does not resolve the mode set")
    if sep is None:
        sep = int(np.ceil(ngrid / np.sqrt(nmax2_band)))     # one shortest wavelength of the band
    return dict(n=n, n2=n2, a_n=a_n, b_n=b_n, ngrid=ngrid, length=length, nmax2=nmax2, sep=int(sep),
                sigma_y=tab["sigma_y"], proxy=proxy_info, kernel=kernel, r0=r0, sign=float(sign), mode_scale=scale,
                deck=os.path.abspath(deck), deck_sha256=sha256(deck), mode_file=os.path.abspath(mode_file),
                mode_file_sha256=sha256(mode_file), overrides=list(overrides), seed_default=get("job", "rng_seed", "0"))


def meta_of(S):
    return {k: v for k, v in S.items() if k not in ("n", "n2", "a_n", "b_n")} | dict(
        nmodes=int(S["n"].shape[0]), hist_bin=HIST_BIN, hist_n=HIST_N, cell_levels=list(CELL_LEVELS))


# ------------------------------------------------------------------------------------------------ reference route
def nu_reference(seed, S):
    """nu field [j0, j1, j2] of one seed through the twin and weights.nu_field."""
    amp_a, amp_b = wt.draws_twin(int(seed), S["n"], REPO_PY)
    return wt.nu_field(amp_a, amp_b, S["n"], S["a_n"], S["b_n"], S["ngrid"])


def _second(nu, idx, sep):
    """Largest value outside the cube of half-width sep cells (periodic) around the flat index idx."""
    n = nu.shape[0]
    j = np.unravel_index(int(idx), nu.shape)
    ar = np.arange(n)
    near = []
    for ax in range(3):
        dd = np.abs(ar - j[ax])
        near.append(np.minimum(dd, n - dd) <= sep)
    mask = near[0][:, None, None] & near[1][None, :, None] & near[2][None, None, :]
    return float(np.where(mask, -np.inf, nu).max())


def record_reference(seed, S):
    nu = nu_reference(seed, S)
    r = np.zeros(1, REC)
    imax, imin = int(nu.argmax()), int(nu.argmin())
    r["seed"], r["smax"], r["smin"] = seed, nu.flat[imax], -nu.flat[imin]
    r["imax"], r["imin"] = imax, imin
    r["s2max"], r["s2min"] = _second(nu, imax, S["sep"]), _second(-nu, imin, S["sep"])
    return r, nu


# ------------------------------------------------------------------------------------------------ batched route
class Batched:
    """nu fields and records of many seeds: fastdraws kernel + one real inverse FFT per batch."""

    def __init__(self, S, device="cpu", threads=None):
        import torch
        import fastdraws as fd
        from nrpic import rng
        self.torch, self.fd, self.S, self.device = torch, fd, S, device
        if threads:
            torch.set_num_threads(int(threads))
        n, ng = S["n"], S["ngrid"]
        nh = ng // 2 + 1
        self.nh, self.npos = nh, ng * ng * nh

        def flat(v):
            return ((v[:, 0] % ng) * ng + (v[:, 1] % ng)) * nh + v[:, 2]

        pos = n[:, 2] > 0
        zero = n[:, 2] == 0
        i1 = np.where(pos | zero, flat(n), flat(-n)).astype(np.int64)
        s1 = np.where(pos | zero, 1.0, -1.0)
        i2 = np.where(zero, flat(-n), -1).astype(np.int64)
        both = np.concatenate([i1, i2[i2 >= 0]])
        if np.unique(both).size != both.size:
            raise ArithmeticError("two wave vectors at one position of the half spectrum")
        ent = np.ascontiguousarray(rng.mode_entity(n[:, 0], n[:, 1], n[:, 2]))
        host = [ent, S["a_n"] / np.sqrt(2.0), S["b_n"] / np.sqrt(2.0), i1, s1, i2]
        self.ent_host = ent
        if device == "cuda":
            from numba import cuda
            torch.zeros(1, device="cuda")                    # torch owns the context; numba joins it
            fd._patch_numba_context()
            self.cuda = cuda
            self.args = [cuda.to_device(np.ascontiguousarray(a)) for a in host]
        else:
            self.args = [np.ascontiguousarray(a) for a in host]
        self.ar = torch.arange(ng, device=device)
        self.buf = None

    def normals(self, seeds):
        """[B, M, 4]: z1, z2 of dof 0 and of dof 256 (numpy), for the comparison with the twin."""
        seeds = np.ascontiguousarray(seeds, dtype=np.uint64)
        if self.device == "cuda":
            out = self.cuda.device_array((seeds.size, self.ent_host.size, 4), dtype=np.float64)
            self.fd.draws(self.cuda.to_device(seeds), self.args[0], out)
            return out.copy_to_host()
        out = np.empty((seeds.size, self.ent_host.size, 4))
        self.fd.draws(seeds, self.ent_host, out)
        return out

    def nu(self, seeds):
        """torch tensor [B, N, N, N] on the device."""
        torch = self.torch
        seeds = np.ascontiguousarray(seeds, dtype=np.uint64)
        nb, ng = seeds.size, self.S["ngrid"]
        if self.buf is None or self.buf.shape[0] != nb:
            self.buf = torch.zeros((nb, self.npos, 2), dtype=torch.float64, device=self.device)
        else:
            self.buf.zero_()
        if self.device == "cuda":
            self.fd.fill(self.cuda.to_device(seeds), *self.args, self.cuda.as_cuda_array(self.buf))
        else:
            self.fd.fill(seeds, *self.args, self.buf.numpy())
        spec = torch.view_as_complex(self.buf).view(nb, ng, ng, self.nh)
        return torch.fft.irfftn(spec, s=(ng, ng, ng), dim=(1, 2, 3), norm="forward")

    def _second(self, nu, idx, sep):
        torch = self.torch
        ng = nu.shape[1]
        near = []
        for j in (idx // (ng * ng), (idx // ng) % ng, idx % ng):
            dd = (self.ar[None, :] - j[:, None]).abs()
            near.append(torch.minimum(dd, ng - dd) <= sep)
        mask = near[0][:, :, None, None] & near[1][:, None, :, None] & near[2][:, None, None, :]
        return nu.masked_fill(mask, float("-inf")).reshape(nu.shape[0], -1).max(dim=1).values

    def records(self, seeds):
        """(REC array of all seeds of the batch, dict of sums over the batch)."""
        nu = self.nu(seeds)
        nb = nu.shape[0]
        if self.device == "cpu":
            return self._records_cpu(seeds, nu.numpy())
        flat = nu.reshape(nb, -1)
        smax, imax = flat.max(dim=1)
        smin, imin = flat.min(dim=1)
        s2max = self._second(nu, imax, self.S["sep"])
        s2min = self._second(-nu, imin, self.S["sep"])
        sums = dict(sum_nu2=float((flat * flat).sum()), sum_nu0=float(flat[:, 0].sum()),
                    sum_nu0sq=float((flat[:, 0] ** 2).sum()),
                    cells_above=[int((flat > t).sum()) for t in CELL_LEVELS],
                    cells_below=[int((flat < -t).sum()) for t in CELL_LEVELS])
        r = np.zeros(nb, REC)
        r["seed"] = seeds
        r["smax"], r["smin"] = smax.cpu().numpy(), (-smin).cpu().numpy()
        r["imax"], r["imin"] = imax.cpu().numpy(), imin.cpu().numpy()
        r["s2max"], r["s2min"] = s2max.cpu().numpy(), s2min.cpu().numpy()
        return r, sums


def _records_cpu(self, seeds, nu):
    """The same records and sums through fastdraws.reduce_cpu (one or two passes per field)."""
    nb, nl = nu.shape[0], len(CELL_LEVELS)
    r = np.zeros(nb, REC)
    smax, smin, s2max, s2min = (np.empty(nb) for _ in range(4))
    imax, imin = np.empty(nb, np.int64), np.empty(nb, np.int64)
    above, below, sums = np.zeros((nb, nl), np.int64), np.zeros((nb, nl), np.int64), np.zeros((nb, 1))
    self.fd.reduce_cpu(np.ascontiguousarray(nu), self.S["sep"], np.array(CELL_LEVELS), smax, imax, smin, imin, s2max,
                       s2min, above, below, sums)
    r["seed"], r["smax"], r["smin"], r["imax"], r["imin"] = seeds, smax, smin, imax, imin
    r["s2max"], r["s2min"] = s2max, s2min
    out = dict(sum_nu2=float(sums.sum()), sum_nu0=float(nu[:, 0, 0, 0].sum()),
               sum_nu0sq=float((nu[:, 0, 0, 0] ** 2).sum()), cells_above=[int(v) for v in above.sum(axis=0)],
               cells_below=[int(v) for v in below.sum(axis=0)])
    return r, out


Batched._records_cpu = _records_cpu


def self_check(bt, S, seeds, log=print):
    """The batched route against the reference on the given seeds: normals bit for bit, nu to 1e-11, records."""
    from nrpic import rng
    seeds = np.asarray(seeds, dtype=np.uint64)
    z = bt.normals(seeds)
    nu = bt.nu(seeds).cpu().numpy()
    rec, sums = bt.records(seeds)
    worst = 0.0
    ref_sq, ref_above, ref_below = 0.0, np.zeros(len(CELL_LEVELS), np.int64), np.zeros(len(CELL_LEVELS), np.int64)
    for i, s in enumerate(seeds):
        ref = np.empty((S["n"].shape[0], 4))
        for d, dof in enumerate((0, rng.stochastic_second_draw(0))):
            ref[:, 2 * d], ref[:, 2 * d + 1] = rng.normal2(seed=int(s), stream=rng.stochastic_mode_stream(dof),
                                                            entity=bt.ent_host, step=0, draw=0)
        if not np.array_equal(ref.view(np.uint64), z[i].view(np.uint64)):
            raise ArithmeticError(f"seed {int(s)}: the batched normals are not the twin's bits "
                                  f"(max difference {np.abs(ref - z[i]).max():.3e})")
        rr, nref = record_reference(int(s), S)
        dn = float(np.abs(nref - nu[i]).max())
        ref_sq += float((nref ** 2).sum())
        ref_above += np.array([(nref > t).sum() for t in CELL_LEVELS])
        ref_below += np.array([(nref < -t).sum() for t in CELL_LEVELS])
        worst = max(worst, dn)
        if dn > 1e-11:
            raise ArithmeticError(f"seed {int(s)}: nu differs from weights.nu_field by {dn:.3e}")
        if rr["imax"][0] != rec["imax"][i] or rr["imin"][0] != rec["imin"][i] or \
                abs(rr["smax"][0] - rec["smax"][i]) > 1e-11 or abs(rr["s2max"][0] - rec["s2max"][i]) > 1e-5 or \
                abs(rr["smin"][0] - rec["smin"][i]) > 1e-11 or abs(rr["s2min"][0] - rec["s2min"][i]) > 1e-5:
            raise ArithmeticError(f"seed {int(s)}: record differs: {rr} against {rec[i]}")
    if abs(sums["sum_nu2"] - ref_sq) > 1e-9 * ref_sq or list(ref_above) != list(sums["cells_above"]) or \
            list(ref_below) != list(sums["cells_below"]):
        raise ArithmeticError(f"sums differ: {sums} against {ref_sq} {ref_above} {ref_below}")
    log(f"self-check: {seeds.size} seeds, normals equal bit for bit, max |nu - reference| = {worst:.2e}", flush=True)
    return worst


# ------------------------------------------------------------------------------------------------ run
def hist_of(s):
    return np.bincount(np.clip(np.floor(s / HIST_BIN).astype(np.int64), 0, HIST_N - 1), minlength=HIST_N)


def chunk_name(first, count):
    return f"chunk_{int(first):020d}_{int(count)}.npz"


def run(a):
    S = setup(a.deck, a.mode_file, a.sign, a.kernel, a.r0, a.sep, a.override or (), a.proxy)
    os.makedirs(a.out, exist_ok=True)
    meta = meta_of(S) | dict(seed0=int(a.seed0), nseed=int(a.nseed), chunk=int(a.chunk), keep_above=float(a.keep_above))
    mpath = os.path.join(a.out, "meta.json")
    if os.path.exists(mpath):
        old = json.load(open(mpath))
        for k in ("deck_sha256", "mode_file_sha256", "sign", "kernel", "r0", "sep", "seed0", "chunk", "keep_above",
                  "overrides", "ngrid", "nmax2", "proxy"):
            if old.get(k) != meta.get(k):
                raise SystemExit(f"{mpath} is of another screen: {k} = {old.get(k)!r}, now {meta.get(k)!r}")
        if old["nseed"] < meta["nseed"]:
            json.dump(meta, open(mpath + ".tmp", "w"), indent=1)
            os.replace(mpath + ".tmp", mpath)
    else:
        tmp = f"{mpath}.{os.getpid()}.tmp"
        json.dump(meta, open(tmp, "w"), indent=1)
        os.replace(tmp, mpath)
    wi, wn = (int(v) for v in a.worker.split("/"))
    bt = Batched(S, a.device, a.threads)
    firsts = [a.seed0 + c for c in range(0, a.nseed, a.chunk)]
    mine = [(k, f) for k, f in enumerate(firsts) if k % wn == wi]
    if a.reverse:                      # card workers start from the far end, processor workers from the near one
        mine = mine[::-1]
    self_check(bt, S, [a.seed0, a.seed0 + a.nseed // 2, a.seed0 + a.nseed - 1])
    t_all, done = time.time(), 0
    for k, first in mine:
        count = min(a.chunk, a.seed0 + a.nseed - first)
        path = os.path.join(a.out, chunk_name(first, count))
        if os.path.exists(path):
            continue
        if a.stop_after and time.time() - t_all > a.stop_after:
            print(f"stopping before chunk {k}: {a.stop_after} s used", flush=True)
            break
        t0 = time.time()
        hmax, hmin = np.zeros(HIST_N, np.int64), np.zeros(HIST_N, np.int64)
        tot = dict(sum_nu2=0.0, sum_nu0=0.0, sum_nu0sq=0.0, cells_above=np.zeros(len(CELL_LEVELS), np.int64),
                   cells_below=np.zeros(len(CELL_LEVELS), np.int64))
        kept = []
        for b0 in range(0, count, a.batch):
            seeds = np.arange(first + b0, first + min(b0 + a.batch, count), dtype=np.uint64)
            r, sums = bt.records(seeds)
            hmax += hist_of(r["smax"])
            hmin += hist_of(r["smin"])
            for key in tot:
                tot[key] = tot[key] + (np.asarray(sums[key]) if key.startswith("cells") else sums[key])
            kept.append(r[np.maximum(r["smax"], r["smin"]) >= a.keep_above])
        rec = np.concatenate(kept)
        dt = time.time() - t0
        tmp = f"{path}.{os.getpid()}.tmp.npz"
        np.savez(tmp, rec=rec, hist_max=hmax, hist_min=hmin, first=np.uint64(first), count=np.int64(count),
                 seconds=dt, sum_nu2=tot["sum_nu2"], sum_nu0=tot["sum_nu0"], sum_nu0sq=tot["sum_nu0sq"],
                 cells_above=tot["cells_above"], cells_below=tot["cells_below"])
        os.replace(tmp, path)
        done += count
        print(f"chunk {k} first {first} count {count}: {dt:.1f} s, {count / dt:.0f} seeds/s, kept {rec.size}, "
              f"max smax {r['smax'].max():.3f}", flush=True)
    dt = time.time() - t_all
    print(f"worker {wi}/{wn}: {done} seeds in {dt:.1f} s ({done / max(dt, 1e-9):.0f} seeds/s incl. start-up), "
          f"device {a.device}, batch {a.batch}", flush=True)


# ------------------------------------------------------------------------------------------------ merge
def merge(directory, write=True):
    meta = json.load(open(os.path.join(directory, "meta.json")))
    files = sorted(f for f in os.listdir(directory) if f.startswith("chunk_") and f.endswith(".npz")
                   and ".tmp" not in f)
    hmax, hmin = np.zeros(HIST_N, np.int64), np.zeros(HIST_N, np.int64)
    ca, cb = np.zeros(len(CELL_LEVELS), np.int64), np.zeros(len(CELL_LEVELS), np.int64)
    recs, n, secs, s2, s0, s0q, ranges = [], 0, 0.0, 0.0, 0.0, 0.0, []
    for f in files:
        z = np.load(os.path.join(directory, f))
        hmax += z["hist_max"]
        hmin += z["hist_min"]
        ca += z["cells_above"]
        cb += z["cells_below"]
        recs.append(z["rec"])
        n += int(z["count"])
        secs += float(z["seconds"])
        s2 += float(z["sum_nu2"])
        s0 += float(z["sum_nu0"])
        s0q += float(z["sum_nu0sq"])
        ranges.append((int(z["first"]), int(z["count"])))
    rec = np.concatenate(recs) if recs else np.zeros(0, REC)
    rec = rec[np.argsort(rec["seed"], kind="stable")]
    if np.unique(rec["seed"]).size != rec.size:
        raise ArithmeticError("a seed appears twice in the records")
    ranges.sort()
    holes = [(a0 + c0, a1) for (a0, c0), (a1, _) in zip(ranges[:-1], ranges[1:]) if a0 + c0 != a1]
    if hmax.sum() != n or hmin.sum() != n:
        raise ArithmeticError("histogram counts differ from the number of seeds")
    ncell = meta["ngrid"] ** 3
    summary = dict(meta=meta, nseed_done=n, nchunks=len(files), complete=bool(n == meta["nseed"] and not holes),
                   holes=holes[:20], first_seed=ranges[0][0] if ranges else None,
                   last_seed=ranges[-1][0] + ranges[-1][1] - 1 if ranges else None, seconds=secs,
                   seeds_per_second=n / secs if secs else None, nrecords=int(rec.size),
                   var_nu_all_cells=s2 / (n * ncell) if n else None, mean_nu0=s0 / n if n else None,
                   var_nu0=s0q / n if n else None, cell_levels=list(CELL_LEVELS),
                   cells_above=[int(v) for v in ca], cells_below=[int(v) for v in cb],
                   smax_max=float(rec["smax"].max()) if rec.size else None,
                   smin_max=float(rec["smin"].max()) if rec.size else None)
    if write:
        json.dump(summary, open(os.path.join(directory, "summary.json"), "w"), indent=1)
        np.savez(os.path.join(directory, "hist.npz"), hist_max=hmax, hist_min=hmin, bin=HIST_BIN, nseed=n)
        np.save(os.path.join(directory, "records.npy"), rec)
    return summary, hmax, hmin, rec


# ------------------------------------------------------------------------------------------------ strata
def edge_bin(e):
    k = int(round(e / HIST_BIN))
    if abs(k * HIST_BIN - e) > 1e-9:
        raise ValueError(f"stratum edge {e} is not a multiple of {HIST_BIN}")
    return k


def strata(directory, edges, members, tail="max", bulk=None, select_seed=20261204):
    """Strata [e_b, e_{b+1}) of s (the last one open above): fractions pi_b = n_b/N with binomial errors, and
    `members` seeds per stratum drawn uniformly without replacement from the stratum's seeds (numpy
    default_rng(select_seed + b)). Stratum membership is by the histogram bin floor(s/0.01), for the fractions and
    for the seeds alike. A stratum whose lower edge is below the screen's keep-above takes its seeds from `bulk`,
    a screen of the same set-up that kept every record (a uniform subsample of seeds)."""
    summary, hmax, hmin, rec = merge(directory, write=False)
    meta, n = summary["meta"], summary["nseed_done"]
    hist = hmax if tail == "max" else hmin
    col = "smax" if tail == "max" else "smin"
    bins = [edge_bin(e) for e in edges] + [HIST_N]
    brec = None
    if bulk:
        bs, _, _, brec = merge(bulk, write=False)
        for k in ("deck_sha256", "mode_file_sha256", "sign", "kernel", "r0", "ngrid", "nmax2", "proxy"):
            if bs["meta"].get(k) != meta.get(k):
                raise SystemExit(f"the bulk screen differs in {k}")
        if bs["meta"]["keep_above"] > 0:
            raise SystemExit("the bulk screen must hold every record (--keep-above 0)")
    out = []
    for b in range(len(edges)):
        lo, hi = bins[b], bins[b + 1]
        nb = int(hist[lo:hi].sum())
        p = nb / n
        src, pool = "screen", rec
        if edges[b] < meta["keep_above"] - 1e-12:
            src, pool = "bulk", brec
        row = dict(stratum=b, lo=float(edges[b]), hi=float(edges[b + 1]) if b + 1 < len(edges) else None, n_b=nb,
                   pi=p, pi_err=float(np.sqrt(p * (1 - p) / n)), pi_rel_err=float(np.sqrt((1 - p) / nb)) if nb else None,
                   source=src, seeds=[], s=[], cell=[], s2=[])
        if pool is not None:
            kb = np.clip(np.floor(pool[col] / HIST_BIN).astype(np.int64), 0, HIST_N - 1)
            cand = pool[(kb >= lo) & (kb < hi)]
            if src == "screen" and cand.size != nb:
                raise ArithmeticError(f"stratum {b}: {cand.size} records for {nb} histogram counts")
            row["n_available"] = int(cand.size)
            pick = np.sort(np.random.default_rng(select_seed + b).choice(cand.size, min(members, cand.size),
                                                                         replace=False))
            sel = cand[pick]
            row["seeds"] = [int(v) for v in sel["seed"]]
            row["s"] = [float(v) for v in sel[col]]
            row["cell"] = [int(v) for v in sel["imax" if tail == "max" else "imin"]]
            row["s2"] = [float(v) for v in sel["s2max" if tail == "max" else "s2min"]]
        out.append(row)
    below = int(hist[:bins[0]].sum())
    return dict(directory=os.path.abspath(directory), bulk=os.path.abspath(bulk) if bulk else None, tail=tail,
                nseed=n, complete=summary["complete"], meta=meta, select_seed=select_seed, members=members,
                below_lowest=dict(hi=float(edges[0]), n=below, pi=below / n), strata=out)


def member_command(meta, seed, name):
    """One line of an `nrpic-run --launcher batch --list` file: <name> <deck> [athena args]."""
    args = " ".join(meta["overrides"])
    return f"{name} {meta['deck']} job/rng_seed={int(seed)}" + (" " + args if args else "")


# ------------------------------------------------------------------------------------------------ CLI
def _add_setup(p):
    p.add_argument("--deck", required=True)
    p.add_argument("--mode-file", default=None, help="rows n2 Re Im: the deck's mode file (default) or a .modes record")
    p.add_argument("--sign", type=float, default=1.0, help="-1 for zeta from the lockstep R of a .modes record")
    p.add_argument("--kernel", default="one", choices=["one", "gbar"])
    p.add_argument("--r0", type=float, default=None)
    p.add_argument("--sep", type=int, default=None, help="half-width in cells of the cube excluded for s2")
    p.add_argument("--override", action="append", help="block/key=value, as on the code's command line")
    p.add_argument("--proxy", default=None, help="Q,G: stratum variable from |n|^2 <= Q on a G^3 sub-lattice")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    _add_setup(p)
    p.add_argument("--seed0", type=int, required=True)
    p.add_argument("--nseed", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--chunk", type=int, default=1 << 20)
    p.add_argument("--batch", type=int, default=4096)
    p.add_argument("--keep-above", type=float, default=0.0)
    p.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    p.add_argument("--threads", type=int, default=None)
    p.add_argument("--worker", default="0/1")
    p.add_argument("--reverse", action="store_true", help="take the chunks from the last one down")
    p.add_argument("--stop-after", type=float, default=0.0, help="start no new chunk after this many seconds")
    p = sub.add_parser("merge")
    p.add_argument("dir")
    p = sub.add_parser("strata")
    p.add_argument("dir")
    p.add_argument("--edges", required=True)
    p.add_argument("--members", type=int, required=True)
    p.add_argument("--tail", default="max", choices=["max", "min"])
    p.add_argument("--bulk", default=None)
    p.add_argument("--select-seed", type=int, default=20261204)
    p.add_argument("--out", required=True)
    p = sub.add_parser("one")
    _add_setup(p)
    p.add_argument("--seed", type=int, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a)
    elif a.cmd == "merge":
        s, *_ = merge(a.dir)
        print(json.dumps(s, indent=1))
    elif a.cmd == "strata":
        res = strata(a.dir, [float(v) for v in a.edges.split(",")], a.members, a.tail, a.bulk, a.select_seed)
        json.dump(res, open(a.out, "w"), indent=1)
        stem = os.path.splitext(a.out)[0]
        with open(stem + ".list", "w") as fp:
            fp.write(f"# members of the screened strata ({a.out}); one line per NR member for\n"
                     f"#   harness/bin/nrpic-run submit --launcher batch --list <this file> ...\n"
                     f"# name = s<stratum>_<seed>; the member differs from the deck in <job> rng_seed alone\n")
            for row in res["strata"]:
                for sd in row["seeds"]:
                    fp.write(member_command(res["meta"], sd, f"s{row['stratum']:02d}_{sd}") + "\n")
        for row in res["strata"]:
            print(f"[{row['lo']:.2f}, {row['hi'] if row['hi'] is not None else float('inf'):.2f})  n_b = {row['n_b']:>11d}  "
                  f"pi = {row['pi']:.4e} +- {row['pi_err']:.1e}  seeds {len(row['seeds'])} ({row['source']})")
    else:
        S = setup(a.deck, a.mode_file, a.sign, a.kernel, a.r0, a.sep, a.override or (), a.proxy)
        r, _ = record_reference(a.seed, S)
        print(r)


if __name__ == "__main__":
    main()
