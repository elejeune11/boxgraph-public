"""Fig. 7(A) (p. 11): the simulated action potential with I_K gating by n^4 (same result as Fig. 3E); time from the foot of the pulse, 1 ms from the stimulus bar, voltage from the panel's 50 mV bar whose top is 0 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.42
    top, bot = L.vbar(m, 402 * k, 155 * k, 305 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 350 * k, 120 * k, 165 * k, w=12)
    tx = float(s1 - s0 + 1)            # the bar below the record is the 1 ms pulse
    m[:, int(402 * k) - 14:int(402 * k) + 15] = False
    col, base, onset = L.trace_reader(m, (85 * k, 320 * k, 15), (40 * k, 25 * k, 415 * k, 347 * k), tx, vy)
    return L.trace_at(col, onset, tx, vy, at, 2.0 / tx)
