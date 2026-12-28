"""Fig. 4 (p. 8): peak test current against the duration of the conditioning pulse. The ordinate runs downwards from 0.7
to 1.0. Axes from the ticks (0.8, 0.9, 1.0; 0.4, 0.8, 1.2 ms); markers by template."""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

SEEDS = {"fig4_circles": [(561, 1944), (863, 1793), (1159, 1521), (1455, 1316), (1757, 996), (2060, 730)],
         "fig4_squares": [(561, 2011), (857, 1944), (1165, 1751), (1461, 1515), (1763, 1268), (2066, 1062)]}


def read(rid, image, at):
    d = L.dark(image)
    cal = L.axes(d, ((270, 292), [808, 1413, 2011], [0.8, 0.9, 1.0]), ((208, 222), [863, 1455, 2060], [0.4, 0.8, 1.2]))
    kind = "square" if "squares" in rid else "open"
    return L.markers(d, cal, SEEDS[rid], kind, 33 if kind == "square" else 34, "square" if kind == "square" else "open circle", reach=20)
