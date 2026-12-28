"""Fig. 15(B) (p. 22): the peak of the model's action potential at pHi 7.3"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    top, bot = L.vbar(m, 592, 260, 620)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    b0, b1 = L.hbar(m, 858, 1220, 1600, w=14)
    tx = (b1 - b0) / 20.0

    c, r = H.tip(m, 150, 195, 20, 120, thick=8)
    return [L.point(c, r, None, vy, 6, x_as=1.0)]
