"""Fig. 14(B), inset (p. 20): the times of the troughs of the spontaneous oscillation about the resting potential, after the first; the inset's time scale is the panel's reduced fourfold, as the legend says"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 2230 / 2010
    top, bot = L.vbar(m, 1897 * k, 1260 * k, 1610 * k)
    b0, b1 = L.hbar(m, 1716 * k, 1030 * k, 1285 * k, w=14)
    tx = (b1 - b0) / 20.0                    # time reduced fourfold: the 5 ms bar is 20 ms here
    vy = (bot - top) / 12.5                  # voltage expanded fourfold: the 50 mV bar is 12.5 mV here
    c0, c1 = int(660 * k), int(1580 * k)
    y = np.array([np.mean(np.nonzero(m[int(1090 * k):int(1160 * k), c])[0]) for c in range(c0, c1)]) + int(1090 * k)
    w = int(1.5 * tx)
    f = np.convolve(np.pad(y, w, mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), mode="valid")
    half = int(5 * tx)
    low = [i for i in range(half, len(f) - half) if f[i] == f[i - half:i + half + 1].max()]       # troughs (rows grow downwards)
    low = [int(np.mean(g)) for g in L.runs(low, gap=int(2 * tx))]

    return [H.value(i + 1, (c - low[0]) / tx, 1.2 + 0.012 * (c - low[0]) / tx, (c0 + c, f[c])) for i, c in enumerate(low) if i]
