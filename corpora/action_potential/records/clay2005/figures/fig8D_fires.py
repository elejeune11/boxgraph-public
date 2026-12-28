"""Fig. 8(D) (p. 14): whether the response to each pulse is an action potential: three peaks above 0 mV are found in the panel, given to the three largest of the printed amplitudes"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    top, bot = L.vbar(m, 1704 * k, 720 * k, 910 * k, w=16)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    c0, c1 = int(1190 * k), int(1400 * k)
    r0, r1 = int(590 * k), int(975 * k)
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
    xs = [3.0, 2.0, 1.0]
    pts = [L.point(c0 + np.mean(t), r0 + topr[t[0]] + 4, None, vy, 5 + 0.01 * (bot - r0 - topr[t[0]]), x_as=x) for t, x in zip(tips, xs)]

    xs = sorted(at)
    over = [q for q in pts if q["y"] > 0]
    return [{"x": x, "y": float(i >= len(xs) - len(over)), "lo": float(i >= len(xs) - len(over)), "hi": float(i >= len(xs) - len(over)),
             "px": over[max(0, min(len(over) - 1, len(xs) - 1 - i))]["px"]} for i, x in enumerate(xs)]
