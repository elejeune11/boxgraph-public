"""Fig. 17 (p. 25): the interval between the pulses in the two records (1 the upper, 2 the lower), from the rows of dots below them, by the 50 ms bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 4030 / 2576
    b0, b1 = L.hbar(m, 976 * k, 890 * k, 1110 * k, w=14)
    tx = (b1 - b0) / 50.0
    res = []
    for i, r in ((1, 435), (2, 938)):
        mk = [(a + b) / 2 for a, b in H.marks_row(m, r * k, 20 * k, 2190 * k, w=12)]
        d = float(np.median(np.diff(mk)))
        n = round((mk[-1] - mk[0]) / d)
        d = (mk[-1] - mk[0]) / n
        res.append(H.value(i, d / tx, 0.015 * d / tx, (mk[0], r * k), note=f"{n + 1} dots"))
    return res
