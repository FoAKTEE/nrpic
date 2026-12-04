"""Reader of AthenaK history files (text, a header line '# [1]=time [2]=dt ...')."""
import numpy as np


def read(path):
    """dict name -> column; later records replace earlier ones of the same time (restarts)."""
    names = None
    with open(path) as f:
        for line in f:
            if line.startswith("#") and "[1]=" in line:
                names = [w.split("=", 1)[1] for w in line[1:].split()]
                break
    if names is None:
        raise ValueError("no header in " + path)
    a = np.loadtxt(path, ndmin=2)
    keep = np.ones(len(a), bool)
    tmin = np.inf
    for i in range(len(a) - 1, -1, -1):
        if a[i, 0] >= tmin:
            keep[i] = False
        else:
            tmin = a[i, 0]
    a = a[keep]
    return {n: a[:, i] for i, n in enumerate(names)}
