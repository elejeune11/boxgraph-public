"""Fig. 17 (p. 25): the times of the action potential peaks after the first in the lower record of the revised model with the Vandenberg-Bezanilla I_Na under a pulse train, by the 50 ms bar"""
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
    top, bot = L.vbar(m, 2233 * k, 635 * k, 850 * k, w=20)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    b0, b1 = L.hbar(m, 976 * k, 890 * k, 1110 * k, w=14)
    tx = (b1 - b0) / 50.0
    tips = H.spike_tips(m, 510 * k, top, 10 * k, 2190 * k)

    return [H.value(i, (c - tips[0][0]) / tx, 1.5 + 0.012 * (c - tips[0][0]) / tx, (c, r)) for i, (c, r) in enumerate(tips[1:], 2)]
