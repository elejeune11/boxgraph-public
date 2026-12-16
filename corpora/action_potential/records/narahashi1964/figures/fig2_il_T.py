"""Fig. 2 (p. 5): leakage current in tetrodotoxin, the filled squares that stand clear of
other markers. See _fig2.py for the calibration and the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.points(image, "square", "filled", "IL in TTX", pad=3.0)
