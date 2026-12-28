"""Fig. 6 (p. 10): the line through the squares (GHK, line a; the dashed single-vacancy line b runs over it), at potentials clear of the squares"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    xa = L.Axis([L.tick_col(m, c * k, 664 * k, 676 * k) for c in (207, 424, 639, 1067, 1285)], [-150, -100, -50, 50, 100])
    ya = L.Axis([L.tick_row(m, r * k, 830 * k, 846 * k) for r in (250, 466, 899, 1115, 1330, 1547)], [4, 2, -2, -4, -6, -8])

    g = lambda v: 0.0537 * v * (np.exp(v / 24) - 1 / 6) / (np.exp(v / 24) - 1)
    return L.curve_at(m, xa, ya, at, (30 * k, 960 * k), near=g, extra=3)
