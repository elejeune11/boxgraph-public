"""Fig. 3(C) (p. 6): the simulated action potential of the HH model with the revised I_K, no accumulation; time from the foot of the pulse, 1 ms from the stimulus bar, voltage from the 50 mV bar whose top is 0 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    top, bot = L.vbar(m, 1735 * k, 200 * k, 365 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 407 * k, 1412 * k, 1462 * k, w=12)
    tx = float(s1 - s0 + 1)            # the bar below the record is the 1 ms pulse
    m[:, int(1735 * k) - 14:int(1735 * k) + 15] = False
    col, base, onset = L.trace_reader(m, (1360 * k, 374 * k, 15), (1300 * k, 30 * k, 1770 * k, 445 * k), tx, vy)
    return L.trace_at(col, onset, tx, vy, at, 2.0 / tx)
