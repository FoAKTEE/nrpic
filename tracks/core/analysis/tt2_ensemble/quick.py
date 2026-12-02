"""Scratch timing of sf_tt2_mean (not a test)."""
import os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tt2 as t2, sf_tt2_mean as tm
P = os.path.join(ROOT, "problems", "scalar")
nn, nmax2, ncyc = 16, 9, 12
ov = [f"mesh/nx1={nn}", f"scalar_field/noise_nmax2={nmax2}",
      "scalar_field/noise_mode_file=" + os.path.join(P, "sr_stochastic_modes.txt")]
t0 = time.time()
mr = tm.from_deck(os.path.join(P, "sr_stochastic.athinput"), ov, n2max=9)
print("pairs", mr.i1.size, "aliased", mr.aliased, "nq", mr.qvec.shape[0])
snap = mr.run(cycles=[ncyc])[0]
print("mean ref", time.time() - t0, "s")
deck = t2.read_deck(os.path.join(P, "sr_stochastic.athinput"), ov)
m = t2.model_from_deck(deck)
ref = t2.Reference(**m)
rs = ref.run([ncyc])[0]
a = mr.draws(m["seed"])
x = mr.realise(snap["Z"]["code"], a)*mr.phase_q[:, None]
idx = np.ravel_multi_index((mr.qvec % nn).T, (nn, nn, nn))
xr = rs["X"][:, idx].T
print("synthesis against Reference:", np.abs(x - xr).max()/np.abs(xr).max())
