"""Fig. 11, middle panel (p. 18): the filled circle at infinite duration, off the end of the time axis: peak I_Na at 0 mV relative to no prepulse, with the membrane kept at -55 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.35
    ya = L.Axis([L.tick_row(m, r * k, 79 * k, 84 * k, w=22) for r in (437, 570, 703, 836, 967, 1098)], [1.0, 0.8, 0.6, 0.4, 0.2, 0.0])
    ya.tilt(m, (600, 3147), (2600, 3171), 240)
    bl, _ = L.blobs(m, 14, box=(960 * k, 700 * k, 1080 * k, 900 * k), min_area=700)
    c, r, w, h, a = max(bl, key=lambda b: b[4])
    return [L.point(c, r, None, ya, 6, x_as=-55.0)]
