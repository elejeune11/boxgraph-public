"""Fig. 8(A) (p. 14): the larger of the two responses that fail to fire, where it is apart from the others; time from the foot of the pulse by the 5 ms bar, 0 mV at the top of the 50 mV bar"""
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

    return H.along(m, xt, ya, at, H.guide([(650, 608), (720, 610), (760, 628), (800, 675), (850, 755), (880, 783), (960, 812), (1040, 818), (1250, 805), (1525, 793)]), 12, max_run=60)
