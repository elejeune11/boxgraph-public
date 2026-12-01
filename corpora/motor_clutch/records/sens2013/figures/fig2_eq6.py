"""Fig. 2: the blue curve (exact solution, Eq. 6), r_on = 2. Calibration in _fig2.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig2", os.path.join(os.path.dirname(__file__), "_fig2.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, F.BLUE, 35.0, "blue curve (Eq. 6)")
