"""Fig. 8 (PDF p. 14): the lower branch (arrows to the left) of the impulse path labelled -2.35
uA/cm2, the upper of the two lower curves; w against u. Calibration in _fig8.py. Seed: the
topmost ink between w = 0.09 and w = 0.03 in the column of u = -60 (the -2.4 path runs lower)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, -60.0, 0, 0.09, 0.03)
