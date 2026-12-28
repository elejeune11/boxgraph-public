"""Fig. 11, top panel (p. 18): the peak of each of the thirteen inward currents, below the line before the step, by the 0.25 mA/cm2 bar, against the prepulse duration written beside it; the amplitude as a positive number"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 2990 / 2576
    top, bot = L.vbar(m, 2411 * k, 590 * k, 790 * k)
    unit = (bot - top) / 0.25                          # pixels per mA/cm2
    b0, b1 = L.hbar(m, 776 * k, 2180 * k, 2425 * k, w=12)
    base = [H.run_at(m, c * k, 115 * k, 10 * k, 50) for c in (220, 250, 440, 470, 540, 580, 760, 790, 950, 990, 1150, 1190, 1350, 1390, 1560, 1590, 1680, 1780, 1880, 1980)]
    base = float(np.median([b[0] for b in base if b]))
    P = [(392, 660), (493, 632), (592, 597), (697, 556), (913, 489), (1117, 490), (1318, 491), (1518, 490), (1708, 461), (1810, 455), (1910, 437), (2015, 414), (2115, 386)]

    res = []
    for t, (c, r) in zip((0.002, 0.004, 0.007, 0.011, 2, 4, 6, 8, 10, 20, 30, 40, 50), P):
        q = [H.run_at(m, c * k + i, r * k, 14 * k, 45) for i in range(-6, 7)]
        y = float(np.percentile([w[0] for w in q if w], 75))
        p = H.value(t, (y - base) / unit, (6 + 0.012 * (y - base)) / unit, (c * k, y))
        res.append(p)
    return res
