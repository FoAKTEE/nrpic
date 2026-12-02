"""Battery R2 of tt2/check: check_pair.py on every sign pair of core's runs, plus the
sensitivity runs (step, interpolation scheme, cadence) on SR32.  Each job single-threaded,
at most --jobs at once.  Usage: python3 run_battery.py OUTDIR [--jobs 5] [--only tag,...]"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
S = '/data/haiyangw/nrpic/scratch/core'
R32 = f'{S}/core-20261202-125400-767e4c2'
R64 = f'{S}/core-20261202-125351-0e785ce'
RS2 = f'{S}/core-20261202-133553-c6c7361'
RUT = f'{S}/core-20261202-135213-51a76ea'
JOBS = {
    'us32': ['--plus', f'{R32}/US32P', '--minus', f'{R32}/US32M', '--base', 'usr',
             '--pair2', f'{R32}/US32P2', f'{R32}/US32M2', '--save', 'us32.npz'],
    'sr32': ['--plus', f'{R32}/SR32P', '--minus', f'{R32}/SR32M', '--base', 'sr', '--save', 'sr32.npz'],
    'sr32_seed2': ['--plus', f'{RS2}/SR32P', '--minus', f'{RS2}/SR32M', '--base', 'sr'],
    'ut32': ['--plus', f'{RUT}/UT32P', '--minus', f'{RUT}/UT32M', '--base', 'usrt', '--save', 'ut32.npz'],
    'sr64': ['--plus', f'{R64}/SR64P', '--minus', f'{R64}/SR64M', '--base', 'sr'],
    'us64': ['--plus', f'{R64}/US64P', '--minus', f'{R64}/US64M', '--base', 'usr'],
    'us32x2': ['--plus', f'{R32}/US32P2', '--minus', f'{R32}/US32M2', '--base', 'usr', '--tmax', '6.0'],
    'sr32_nsub4': ['--plus', f'{R32}/SR32P', '--minus', f'{R32}/SR32M', '--base', 'sr', '--nsub', '4'],
    'sr32_lagr': ['--plus', f'{R32}/SR32P', '--minus', f'{R32}/SR32M', '--base', 'sr', '--scheme', 'lagrange'],
    'sr32_herm': ['--plus', f'{R32}/SR32P', '--minus', f'{R32}/SR32M', '--base', 'sr', '--scheme', 'hermite'],
    'ut32_herm': ['--plus', f'{RUT}/UT32P', '--minus', f'{RUT}/UT32M', '--base', 'usrt', '--scheme', 'hermite'],
    'sr32_every2': ['--plus', f'{R32}/SR32P', '--minus', f'{R32}/SR32M', '--base', 'sr', '--every', '2'],
    'us32_every2': ['--plus', f'{R32}/US32P', '--minus', f'{R32}/US32M', '--base', 'usr', '--every', '2',
                    '--tmax', '6.0'],
    'ut32_every2': ['--plus', f'{RUT}/UT32P', '--minus', f'{RUT}/UT32M', '--base', 'usrt', '--every', '2'],
    'sr32_leak': ['--plus', f'{R32}/SR32P', '--minus', f'{R32}/SR32M', '--base', 'sr', '--leak1'],
    'us32_leak': ['--plus', f'{R32}/US32P', '--minus', f'{R32}/US32M', '--base', 'usr', '--leak1', '--tmax', '6.0'],
    'sr64_leak': ['--plus', f'{R64}/SR64P', '--minus', f'{R64}/SR64M', '--base', 'sr', '--leak1'],
}
ORDER = ['sr64', 'us64', 'us32', 'ut32', 'sr32', 'sr32_seed2', 'us32x2', 'sr32_nsub4', 'sr32_lagr',
         'sr32_herm', 'ut32_herm', 'sr32_every2', 'us32_every2', 'ut32_every2',
         'sr32_leak', 'us32_leak', 'sr64_leak']

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--jobs', type=int, default=5)
ap.add_argument('--only', default='')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
todo = [t for t in ORDER if (not a.only and not t.endswith('_leak')) or t in a.only.split(',')]
env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
running = {}
t0 = time.time()
while todo or running:
    while todo and len(running) < a.jobs:
        tag = todo.pop(0)
        log = open(f'{a.out}/{tag}.log', 'w')
        cmd = [sys.executable, f'{HERE}/check_pair.py', a.out, '--tag', tag] + JOBS[tag]
        running[tag] = (subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env), log)
        print(f'[{time.time() - t0:6.0f}s] start {tag}', flush=True)
    for tag, (p, log) in list(running.items()):
        if p.poll() is not None:
            log.close()
            print(f'[{time.time() - t0:6.0f}s] end {tag} exit {p.returncode}', flush=True)
            del running[tag]
    time.sleep(2)
print('battery done', f'{time.time() - t0:.0f} s')
