"""The whole reading of the delta-N measurement (journal entry 6): for every member a
directory of links to its runs (o<p|m><i>) and to Track E's runs without the option
(f<p|m><i>), the reader kf_dn_read.py on it, then the table and figure of kf_dn_table.py.

    python3 kf_dn_all.py <out> --eoff DIR --member NAME=DIR[,DIR..]:LO-HI [...]
                         [--dumps 2,3,4] [--procs 6] [--predict FILE] [--bytes A=B ...]

NAME=DIR[,DIR]:LO-HI: the member's run directories (each holds o<p|m><i>; the first that
has a seed is taken) and its seeds.  The member k may point at Track E's own run directory
(its op<i>, om<i> are member k, run with the executable of core/kick-order2).
Environment: KF_E_TRK, the snapshot of tracks/E-stoch-inf for the reader's modules.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--eoff", required=True)
    ap.add_argument("--member", nargs="+", required=True)
    ap.add_argument("--dumps", default="2,3,4")
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--predict", default="")
    ap.add_argument("--bytes", nargs="*", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tab = []
    for item in a.member:
        name, rest = item.split("=")
        dirs, seeds = rest.split(":")
        lo, hi = (int(x) for x in seeds.split("-"))
        ldir = os.path.join(a.out, "links", name)
        os.makedirs(ldir, exist_ok=True)
        for i in range(lo, hi + 1):
            for sg in "pm":
                src = [os.path.join(d, "o%s%03d" % (sg, i)) for d in dirs.split(",")]
                src = [s for s in src if os.path.isdir(s)]
                assert src, (name, i, sg)
                for nm, target in (("o%s%03d" % (sg, i), src[0]),
                                   ("f%s%03d" % (sg, i), os.path.join(a.eoff, "f%s%03d" % (sg, i)))):
                    link = os.path.join(ldir, nm)
                    if not os.path.lexists(link):
                        os.symlink(os.path.abspath(target), link)
        out = os.path.join(a.out, name)
        log = os.path.join(a.out, name + ".log")
        with open(log, "w") as fp:
            r = subprocess.run([sys.executable, os.path.join(HERE, "kf_dn_read.py"), out,
                                "--run", ldir, "--seeds", seeds, "--procs", str(a.procs),
                                "--dumps", a.dumps], stdout=fp, stderr=subprocess.STDOUT)
        print("member", name, "seeds", seeds, "reader exit", r.returncode, flush=True)
        if r.returncode != 0:
            print(open(log).read()[-3000:])
            raise SystemExit(1)
        tab.append("%s=%s" % (name, out))
    cmd = [sys.executable, os.path.join(HERE, "kf_dn_table.py"), a.out, "--member"] + tab
    if a.predict:
        cmd += ["--predict", a.predict]
    if a.bytes:
        cmd += ["--bytes"] + a.bytes
    raise SystemExit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    main()
