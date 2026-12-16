"""Fig. 10 (PDF p. 15): the first impulse's path from the zero-current resting point after the step
of I = -10 uA/cm2, its lower branch (single line, arrow pointing left, below the limit cycle),
w against u. Calibration in _fig10.py. Seed: the topmost ink between w = 0.0 and w = -0.15 in the
column of u = -60."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, -60.0, 0, 0.0, -0.15)
