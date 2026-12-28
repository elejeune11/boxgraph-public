"""Fig. 7 (p. 11): normalized tail currents against potential. Axes from the ticks (0.2 to 1.0; 0, 40, 80 mV; the tick at
-40 mV is under a marker); circles by template."""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

K = 1.5553
OPEN = [(367, 1624), (433, 1459), (501, 948), (572, 580), (639, 460), (711, 294), (777, 312), (845, 254), (913, 338), (986, 298), (1053, 287)]
FILLED = [(437, 1610), (503, 1578), (567, 1550), (641, 1511), (713, 1511), (776, 1436), (845, 1390), (912, 1324), (981, 1255),
          (1046, 1200), (1119, 1171), (1180, 1088), (1252, 1057)]


def read(rid, image, at):
    d = L.dark(image)
    cal = L.axes(d, ((282, 308), [K * v for v in (283, 554, 826, 1093, 1364)], [1.0, 0.8, 0.6, 0.4, 0.2]),
                 ((2500, 2530), [K * v for v in (640, 912, 1184)], [0, 40, 80]))
    op = rid == "fig7_I1"
    return L.markers(d, cal, [(K * c, K * r) for c, r in (OPEN if op else FILLED)], "open" if op else "filled", 29 if op else 33,
                     "open circle, I1" if op else "filled circle, I2", reach=12)
