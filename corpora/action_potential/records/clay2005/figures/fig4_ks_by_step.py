"""Fig. 4, bottom panel (p. 8): the filled circles for the four steps whose currents are drawn, against the potential of the step: the circles labelled 50 mV and 40 are the last two, and the others are counted back from them in steps of 10 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    _p = importlib.util.spec_from_file_location("clay2005_f4", Path(__file__).with_name("fig4_measured.py"))
    F = importlib.util.module_from_spec(_p)
    _p.loader.exec_module(F)
    pts = sorted(F.read(image, []), key=lambda p: p["x"])
    v = {50 - 10 * i: p for i, p in enumerate(reversed(pts))}
    return [{**v[int(a)], "x": a} for a in at]
