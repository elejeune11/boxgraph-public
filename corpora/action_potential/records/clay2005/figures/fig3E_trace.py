"""Fig. 3(E) (p. 6): the simulated action potential of the HH model with the revised I_K and K+ accumulation; time from the foot of the pulse, 1 ms from the stimulus bar, voltage from the 50 mV bar whose top is 0 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    top, bot = L.vbar(m, 1340 * k, 770 * k, 940 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 981 * k, 1022 * k, 1070 * k, w=12)
    tx = float(s1 - s0 + 1)            # the bar below the record is the 1 ms pulse
    m[:, int(1340 * k) - 14:int(1340 * k) + 15] = False
    col, base, onset = L.trace_reader(m, (960 * k, 945 * k, 15), (905 * k, 610 * k, 1370 * k, 985 * k), tx, vy)
    return L.trace_at(col, onset, tx, vy, at, 2.0 / tx)
