"""Fig. 9 (p. 12): recovery from inactivation. Axes from the ticks (0.2 to 1.0; 2 to 10 ms); filled circles and squares by
template."""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

K = 1.3404
CIRC = [(275, 1304), (343, 1151), (482, 826), (622, 602), (898, 387), (1584, 248)]
SQ = [(246, 1082), (278, 781), (301, 605), (342, 423), (482, 259), (623, 239), (896, 243)]


def read(rid, image, at):
    d = L.dark(image)
    cal = L.axes(d, ((292, 314), [K * v for v in (165, 438, 717, 986, 1262)], [1.0, 0.8, 0.6, 0.4, 0.2]),
                 ((2025, 2045), [K * v for v in (481, 756, 1031, 1307, 1583)], [2, 4, 6, 8, 10]))
    c = rid == "fig9_m70"
    return L.markers(d, cal, [(K * a, K * b) for a, b in (CIRC if c else SQ)], "filled" if c else "fsquare", 26, "filled circle" if c else "filled square", reach=12)
