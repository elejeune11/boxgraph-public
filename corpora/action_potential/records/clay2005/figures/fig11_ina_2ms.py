"""Fig. 11, top panel (p. 18): the Na+ current in the step to 0 mV after the 2 ms prepulse, from its peak on; time from the first dot of the record, taken as the start of the step, by the 3 ms bar; inward negative, zero at the line before the step"""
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

    xt = H.scale_from(305 * k, 305 * k + (b1 - b0), 0.0, 3.0, mis=7)
    ya = H.scale_from(base, base + 0.25 * unit, 0.0, -0.25, mis=3)
    return H.along(m, xt, ya, at, H.guide([(392, 660), (430, 625), (460, 575), (500, 505), (550, 430), (600, 370), (650, 318), (700, 285), (750, 255), (797, 235)], k), 14, max_run=34)
