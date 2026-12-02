"""Test of the time derivative of the first-order kick of Pi that the member time uses
(tracks/core/JOURNAL-kick-family.md, entry 2, prediction U1).

    python3 kf_dsdt.py <out> <run directory of S_time_P with a report of >= 12 calls>

The run writes a dump with the kick field I_R (noise0) of the state at every cycle and a
.modes file with the kick factor of Pi; the report line of the member holds the rms of
d(sPi)/dt of every stage.  Here d(sPi)/dt at t = 2 dt is formed from the five dumps of the
cycles 0 to 4 with the five-point difference, and its rms is compared with the report of
the first stage of the third step (the state of dump 2).
"""
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
sys.path.insert(0, os.path.join(HERE, "..", "kick_order2"))

from nrpic import scalar_field as sf      # noqa: E402
import k2_scalar as ks                    # noqa: E402


def main():
    out, run = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    dumps = sorted(glob.glob(os.path.join(run, "*.sf.?????.dump")))[:5]
    t, s = [], []
    for d in dumps:
        x = sf.read_dump(d)
        fac = ks.kick_factors(d[:-len(".dump")] + ".modes")
        t.append(x["time"])
        s.append(fac["pi"]*x["fields"]["noise0"])
    t = np.array(t)
    dt = np.diff(t)
    assert np.allclose(dt, dt[0], rtol=1e-9), dt
    d5 = (s[0] - 8.0*s[1] + 8.0*s[3] - s[4])/(12.0*dt[0])
    d3 = (s[3] - s[1])/(2.0*dt[0])
    rep = []
    for line in open(os.path.join(run, "athena.log")):
        m = re.search(r"noise_kick_consistent  time (\S+)  member (\d+)  rms f (\S+)"
                      r"  d\(sPi\)/dt (\S+)", line)
        if m:
            rep.append((float(m.group(1)), float(m.group(3)), float(m.group(4))))
    first = [r for r in rep if abs(r[0] - t[2]) < 1e-9][0]
    res = dict(t=t.tolist(), dt=float(dt[0]), time_of_report=first[0],
               rms_report=first[2], rms_five_point=float(np.sqrt((d5**2).mean())),
               rms_three_point=float(np.sqrt((d3**2).mean())),
               rms_sPi=float(np.sqrt((s[2]**2).mean())), rms_f_report=first[1])
    res["ratio_five"] = res["rms_report"]/res["rms_five_point"]
    res["ratio_three"] = res["rms_report"]/res["rms_three_point"]
    res["five_minus_three_rel"] = float(np.sqrt(((d5 - d3)**2).mean()))/res["rms_five_point"]
    with open(os.path.join(out, "kf_dsdt.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
