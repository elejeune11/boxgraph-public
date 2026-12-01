"""Fig. 3(c): the purple-red (stable) trace, read on its late plateau. Calibration and tracing in _fig3cd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_fig3cd", os.path.join(os.path.dirname(__file__), "_fig3cd.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "3c", "purple", 18.0, "purple-red trace (stable regime)", near_y=0.81)
