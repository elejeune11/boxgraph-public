"""Fig. 10 (p. 16): steady-state curves. Axes from the ticks (0 to 1.0; -100 to 0 mV); each curve is followed column by
column from seeds."""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

K = 1.4818
# each curve in pieces (seed; columns), leaving out where it crosses another curve at a shallow angle
CURVE = {"fig10_hinf": ("curve h_inf", [((500, 122), (354, 990)), ((1130, 1492), (1092, 1172)), ((1300, 1640), (1205, 1488))]),
         "fig10_K500": ("curve kappa/lambda = 500", [((905, 505), (836, 1040)), ((1110, 1525), (1086, 1148)), ((1210, 1648), (1185, 1262))]),
         "fig10_K1000": ("curve kappa/lambda = 1000", [((868, 570), (797, 1115)), ((1240, 1681), (1175, 1305))]),
         "fig10_K5000": ("curve kappa/lambda = 5000", [((850, 1165), (821, 1075))]),
         "fig10_m3": ("curve m3_inf, x1", [((1000, 1690), (952, 1070)), ((1350, 1145), (1200, 1835))])}


def read(rid, image, at):
    d = L.dark(image)
    cal = L.axes(d, ((293, 315), [K * v for v in (52, 381, 705, 1030, 1357, 1685)], [1.0, 0.8, 0.6, 0.4, 0.2, 0.0]),
                 ((2695, 2715), [K * v for v in (181, 501, 823, 1151, 1474, 1800)], [-100, -80, -60, -40, -20, 0]))
    what, parts = CURVE[rid]
    tr = L.join([L.follow(d, (K * s[0], K * s[1]), int(K * cc[0]), int(K * cc[1])) for s, cc in parts])
    return L.read_curve(tr, cal, at, what, dx=float(np.hypot(4, cal["mx"])), zero_px=cal["my"])
