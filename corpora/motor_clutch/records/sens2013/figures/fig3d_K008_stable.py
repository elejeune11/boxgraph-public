"""Fig. 3(d): the black line (K/(N k_b) = 0.08) right of its upper-velocity dot. Calibration and tracing in _fig3cd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3cd", os.path.join(os.path.dirname(__file__), "_fig3cd.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "3d", "black", 95.0, "black line, stable segment above the stick-slip range")
