"""Fig. 4: the purple-red line, v0 = v*. Calibration and tracing in _fig4.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig4", os.path.join(os.path.dirname(__file__), "_fig4.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, F.RED, 2.0, "purple-red line (v0 = v*)")
