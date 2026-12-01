"""Fig. 3(d): the two black dots (ends of the stick-slip range, K/(N k_b) = 0.08). Calibration and tracing in _fig3cd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3cd", os.path.join(os.path.dirname(__file__), "_fig3cd.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.dots(image, "black", "black dot (K/(N k_b) = 0.08)")
