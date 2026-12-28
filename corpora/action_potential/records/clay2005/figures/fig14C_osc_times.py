"""Fig. 14(C) (p. 20): the times of the troughs of the growing oscillation before the first action potential, after the first trough, by the 50 ms bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    b0, b1 = L.hbar(m, 916, 1100, 1450, w=14)
    tx = (b1 - b0) / 50.0
    c0, c1 = 125, 990
    y = np.array([np.mean(np.nonzero(m[660:770, c])[0]) for c in range(c0, c1)]) + 660.0
    low, high = [], []
    f = np.convolve(np.pad(y, 6, mode="edge"), np.ones(13) / 13, mode="valid")
    h = int(6 * tx)
    low = [int(np.mean(g)) for g in L.runs([i for i in range(h, len(f) - 20) if f[i] == f[i - h:i + h + 1].max()], gap=12)]

    return [H.value(i, (c - low[0]) / tx, 1.6 + 0.01 * (c - low[0]) / tx, (c0 + c, f[c])) for i, c in enumerate(low[1:], 2)]
