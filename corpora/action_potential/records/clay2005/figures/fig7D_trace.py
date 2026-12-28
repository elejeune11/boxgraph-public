"""Fig. 7(D) (p. 11): the simulated action potential with I_K gating by the Clay (1995) gating model; time from the foot of the pulse, 1 ms from the stimulus bar, voltage from the panel's 50 mV bar whose top is 0 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.42
    top, bot = L.vbar(m, 1859 * k, 165 * k, 318 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 361 * k, 1575 * k, 1618 * k, w=12)
    tx = float(s1 - s0 + 1)            # the bar below the record is the 1 ms pulse
    m[:, int(1859 * k) - 14:int(1859 * k) + 15] = False
    col, base, onset = L.trace_reader(m, (1545 * k, 338 * k, 15), (1500 * k, 55 * k, 1866 * k, 356 * k), tx, vy)
    return L.trace_at(col, onset, tx, vy, at, 2.0 / tx)
