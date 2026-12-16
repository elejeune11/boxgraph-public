"""Fig. 10 (PDF p. 15): the lower branch of the HH stable limit cycle (I = -10 uA/cm2), w against u,
the double line labelled "Stable limit cycle" (arrows pointing left). Calibration in _fig10.py.
Seed: the topmost ink between w = 0.1 and w = 0.0 in the column of u = -60 (the path from the
resting point runs lower, below w = 0, there; an arrowhead lies higher); the two passes joined by closing gaps under 15 px."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, -60.0, 0, 0.1, 0.0, close=15)
