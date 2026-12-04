"""Iteration probe (not registered): does the numba kernel return the twin's bits, on processors and on a card?"""
import os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "python")))
from nrpic import rng
import fastdraws as fd

r = np.arange(-8, 9)
n = np.stack(np.meshgrid(r, r, r, indexing="ij"), -1).reshape(-1, 3)
ent = rng.mode_entity(n[:, 0], n[:, 1], n[:, 2])
seeds = np.array([0, 1, 20261115, 2**32 + 5, 2**63 + 12345, 2**64 - 1, 10**13 + 7], dtype=np.uint64)
ref = np.empty((seeds.size, ent.size, 4))
for i, s in enumerate(seeds):
    ref[i, :, 0], ref[i, :, 1] = rng.normal2(seed=s, stream=rng.stochastic_mode_stream(0), entity=ent, step=0, draw=0)
    ref[i, :, 2], ref[i, :, 3] = rng.normal2(seed=s, stream=rng.stochastic_mode_stream(256), entity=ent, step=0, draw=0)
assert int(rng.stochastic_mode_stream(0)[0]) == int(fd.STREAM_A) and int(rng.stochastic_mode_stream(256)[0]) == int(fd.STREAM_B)
out = np.empty_like(ref)
t = time.time(); fd.draws(seeds, ent, out); print("cpu compile+run", time.time() - t)
print("cpu bits equal:", np.array_equal(out.view(np.uint64), ref.view(np.uint64)), "max abs diff", np.abs(out - ref).max())
big = np.arange(4096, dtype=np.uint64); ob = np.empty((big.size, ent.size, 4))
t = time.time(); fd.draws(big, ent, ob); dt = time.time() - t
print("cpu keys/s", big.size * ent.size * 2 / dt, "threads", os.environ.get("NUMBA_NUM_THREADS"))
print("moments", ob.mean(), ob.var())
try:
    from numba import cuda
    fd._patch_numba_context()
    if True:
        d = cuda.device_array(ref.shape, dtype=np.float64)
        t = time.time(); fd.draws(cuda.to_device(seeds), cuda.to_device(ent), d); g = d.copy_to_host(); print("gpu compile+run", time.time() - t)
        print("gpu bits equal:", np.array_equal(g.view(np.uint64), ref.view(np.uint64)), "max abs diff", np.abs(g - ref).max())
        big = np.arange(65536, dtype=np.uint64); d = cuda.device_array((big.size, ent.size, 4), dtype=np.float64)
        sb, eb = cuda.to_device(big), cuda.to_device(ent)
        t = time.time(); import torch; torch.cuda.synchronize(); t = time.time(); fd.draws(sb, eb, d); torch.cuda.synchronize(); dt = time.time() - t
        print("gpu keys/s", big.size * ent.size * 2 / dt)
        pass
        tt = torch.as_tensor(d, device="cuda"); print("torch view", tt.shape, float(tt.mean()), float(tt.var()))
except Exception as e:
    import traceback; traceback.print_exc()
