"""Fig. 2, bottom panel (p. 5): the solid curve labelled m_oo^3 (HH), at potentials between the circles"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    xa, _ = L.axes(m, [(113 * k, -80), (347 * k, -60), (582 * k, -40), (816 * k, -20), (1287 * k, 20)],
                   [(437 * k, 0.5)], (804 * k, 814 * k), (1054 * k, 1064 * k))
    ya = L.Axis([L.tick_row(m, 52 * k, 1054 * k, 1064 * k), L.tick_row(m, 437 * k, 1054 * k, 1064 * k),
                 L.tick_row(m, 822 * k, 1100 * k, 1250 * k)], [1.0, 0.5, 0.0])

    def g(v):
        a = 0.1 * (v + 35.001) / (1 - np.exp(-0.1 * (v + 35.001)))
        return (a / (a + 4 * np.exp(-(v + 60) / 18))) ** 3
    return L.curve_at(m, xa, ya, at, (40 * k, 818 * k), near=g)
