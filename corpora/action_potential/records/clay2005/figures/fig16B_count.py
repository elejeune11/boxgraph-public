"""Fig. 16(B) (p. 23): the number of action potentials of the HH model in the 105 Hz pulse train (each upstroke crossing the level of the top of the 50 mV bar), indexed by the pulse frequency"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.38
    top, bot = L.vbar(m, 1549 * k, 675 * k, 865 * k)
    row = m[int(top) - 60, int(80 * k):int(1470 * k)]
    g = L.runs(np.nonzero(row)[0], gap=60)
    n = float(len(g))
    return [{"x": 105.0, "y": n, "lo": n, "hi": n, "px": [80 * k + g[-1][0], float(top) - 60]}]
