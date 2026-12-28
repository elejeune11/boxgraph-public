"""Fig. 8(A) (p. 14): the action potential that peaks first, up to its peak and down to where the others cross it; time from the foot of the pulse by the 5 ms bar, 0 mV at the top of the 50 mV bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    m[:, 1580:] &= False
    m0 = L.ink(image)
    top, bot = L.vbar(m0, 1612, 280, 700)
    ya = H.scale_from(top, bot, 0.0, -50.0, mis=3)
    b0, b1 = L.hbar(m0, 931, 280, 960, w=16)
    rest = np.median([H.run_at(m, c, 752, 14, 50)[0] for c in range(240, 295, 5)])
    on = next(c for c in range(290, 400) if all(H.run_at(m, c + i, rest, 90, 60)[0] < rest - 5 for i in range(6)))
    xt = H.scale_from(on, on + (b1 - b0), 0.0, 5.0, mis=6)

    return H.along(m, xt, ya, at, H.guide([(305, 752), (415, 645), (470, 640), (520, 615), (550, 565), (575, 490), (588, 370), (600, 250), (615, 120), (630, 92), (650, 125), (672, 210), (695, 310)]), 12, max_run=60)
