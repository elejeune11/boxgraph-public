"""Fig. 14(C) (p. 20): how far the potential falls from each crest of the growing oscillation to the next trough, by the 50 mV bar"""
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

    top, bot = L.vbar(m, 2180, 360, 745)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    tips = H.spike_tips(m, 60, 400, 960, 2060)

    g = np.convolve(np.pad(y, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    res = []
    for i, c in enumerate(low[1:], 2):
        a, b = g[low[i - 2]:c].min(), g[max(0, c - 12):c + 13].max()
        res.append(H.value(i, (b - a) * abs(vy.k), 4 * abs(vy.k), (c0 + c, b)))
    return res
