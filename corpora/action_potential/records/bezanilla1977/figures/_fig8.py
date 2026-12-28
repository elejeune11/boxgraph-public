"""Fig. 8 (p. 11): normalized peak current of the second pulse against the potential of the first. Axes from the ticks
(0.2 to 1.0; -80 to 80 mV; the ordinate is broken below 0.2); circles by template. The filled circle at -70 mV is the
normalizing value, with no first pulse."""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

P = 1200 / 300 * 2550 / 1688.0
SEEDS = [(763, 1198, "filled"), (777, 1199), (788, 1210), (794, 1216), (802, 1240), (810, 1273), (818, 1312), (825, 1357), (834, 1384),
         (841, 1411), (848, 1429), (857, 1434), (871, 1447), (886, 1444), (902, 1447), (917, 1441), (932, 1435), (947, 1435),
         (961, 1429), (975, 1429), (991, 1435), (1006, 1421)]


def read(rid, image, at):
    d = L.dark(image)
    cal = L.axes(d, ((288, 304), [P * r - 7050 for r in (1198, 1259, 1319, 1380, 1440)], [1.0, 0.8, 0.6, 0.4, 0.2]),
                 ((1790, 1812), [P * c - 3900 for c in (751, 811, 872, 932, 992)], [-80, -40, 0, 40, 80]))
    return [q for s in SEEDS for q in L.markers(d, cal, [(P * s[0] - 3900, P * s[1] - 7050)], s[2] if len(s) > 2 else "open",
                                               28 if len(s) > 2 else 25, "filled circle (no first pulse)" if len(s) > 2 else "open circle", reach=18)]
