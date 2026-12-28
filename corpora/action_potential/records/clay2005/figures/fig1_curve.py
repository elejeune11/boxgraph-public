"""Fig. 1 (p. 4): the drawn curve (the paper's best fit of the GHK equation), at potentials clear of the circles"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    xa, ya = L.axes(m, [(279 * k, -125), (450 * k, -100), (626 * k, -75), (797 * k, -50), (973 * k, -25), (1317 * k, 25)],
                    [(428 * k, 3), (590 * k, 2), (753 * k, 1), (1079 * k, -1)], (899 * k, 909 * k), (1147 * k, 1157 * k))

    g = lambda v: 0.00567 * v * (np.exp((v + 65) / 24) - 1) / (np.exp(v / 24) - 1)   # only to choose the run
    return L.curve_at(m, xa, ya, at, (330 * k, 1070 * k), near=g)
