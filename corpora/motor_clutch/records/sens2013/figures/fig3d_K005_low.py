"""Fig. 3(d): the red line (K/(N k_b) = 0.05) left of its lower-velocity dot. Calibration and tracing in _fig3cd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3cd", os.path.join(os.path.dirname(__file__), "_fig3cd.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "3d", "red", 6.0, "red line, stable segment below the stick-slip range")
