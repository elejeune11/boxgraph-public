"""Fig. 3(b): the purple-red boundary, r_on = 1. Calibration in _fig3b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3b", os.path.join(os.path.dirname(__file__), "_fig3b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, F.RED, 100.0, "purple-red line (r_on = 1)")
