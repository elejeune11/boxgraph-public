"""Fig. 8(C) (p. 14): the peaks of the three action potentials of the model with g'_Na = 65 mS/cm2, the earliest given the largest pulse"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    top, bot = L.vbar(m, 740 * k, 730 * k, 920 * k, w=16)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    c0, c1 = int(220 * k), int(430 * k)
    r0, r1 = int(640 * k), int(1005 * k)
    m = L.despeckle(m, (c0 - 60, r0, c1 + 60, r1), 150)
    topr = np.array([(np.nonzero(m[r0:r1, c])[0][0] if m[r0:r1, c].any() else r1 - r0) for c in range(c0, c1)], float)
    tips = []                          # local tops of the upper envelope: the peaks of the three action potentials
    w = int(22 * k)
    for i in range(len(topr)):
        a, b = max(0, i - w), min(len(topr), i + w + 1)
        if topr[i] == topr[a:b].min() and topr[i] < (top - r0) and topr[a:b].max() - topr[i] > 25:
            if tips and i - tips[-1][-1] < w:
                tips[-1].append(i)
            else:
                tips.append([i])
    if len(tips) != 3:
        raise ValueError(f"{len(tips)} peaks found, three drawn")
    xs = [11.0, 10.0, 9.85]
    return [L.point(c0 + np.mean(t), r0 + topr[t[0]] + 4, None, vy, 5 + 0.01 * (bot - r0 - topr[t[0]]), x_as=x) for t, x in zip(tips, xs)]
