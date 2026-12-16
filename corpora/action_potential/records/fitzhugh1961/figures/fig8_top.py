"""Fig. 8 (PDF p. 14): the upper branch (arrow to the right) of the impulse paths for the steps
labelled -2.35 and -2.4 uA/cm2, which are drawn on top of each other there; w against u.
Calibration in _fig8.py. Seed: the topmost ink between w = 0.38 and w = 0.3 in the column of
u = -60."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, -60.0, 0, 0.38, 0.3)
