"""Fig. 3(d): the thin blue line (stationary law, Eq. 2, r_on = 5), where it is not covered. Calibration and tracing in _fig3cd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3cd", os.path.join(os.path.dirname(__file__), "_fig3cd.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "3d", "blue", 150.0, "thin blue line (Eq. 2)")
