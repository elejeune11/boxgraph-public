"""Fig. 1, inset (p. 4): the K+ current record after the second step, to -110 mV (levels in the order of the drawn protocol, 10 mV on top); time from that step, taken where the records begin; read only while it is apart from its neighbours"""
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

    t2 = 1326.0
    xt = H.scale_from(t2, t2 + (xa.px(30) - xa.px(20)), 0.0, 10.0, mis=3)
    return H.along(m, xt, ya, at, H.guide([(1334, 1210), (1345, 1192), (1370, 1165), (1395, 1148)]), 16, max_run=45, slack=3)
