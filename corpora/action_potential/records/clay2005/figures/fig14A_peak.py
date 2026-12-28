"""Fig. 14(A) (p. 20): the peak of the recorded action potential at pHi 7.3, by the 50 mV bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 2230 / 2010
    top, bot = L.vbar(m, 1893 * k, 325 * k, 680 * k)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    b0, b1 = L.hbar(m, 759 * k, 1270 * k, 1535 * k, w=14)
    tx = (b1 - b0) / 5.0

    c, r = H.tip(m, 370 * k, 440 * k, 30 * k, 150 * k, thick=8)
    return [L.point(c, r, None, vy, 5, x_as=1.0)]
