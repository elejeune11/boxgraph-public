"""Fig. 1, inset (p. 4): the K+ current record during the 30 ms step to -30 mV, as fig1_ik_m30, but with time from the step itself, taken where the zero line drawn before it ends (about 2 ms on the inset's axis)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    xa = L.Axis([L.tick_col(m, c, 1256, 1268) for c in (468, 860, 1252)], [10, 20, 30])
    ya = L.Axis([L.tick_row(m, 692, 86, 100), L.tick_row(m, 1114, 100, 144)], [2, 0])
    # the zero line of the inset ends where the first step begins; the second step begins where the tails begin
    zero_end = max(np.nonzero(m[1106:1122, 80:160].sum(axis=0) >= 5)[0]) + 80

    t0 = xa.val(zero_end)
    xt = H.scale_from(zero_end, xa.px(t0 + 30.0), 0.0, 30.0, mis=8)
    return H.along(m, xt, ya, at, H.guide([(165, 1098), (240, 1102), (330, 1088), (468, 1064), (860, 1005), (1252, 972), (1520, 960)]), 14, max_run=40)
