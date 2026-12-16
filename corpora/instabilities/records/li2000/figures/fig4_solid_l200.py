"""Fig4.  (p. 7): the solid curve below the dashed lambda = 200 curve (lowest). Calibration and tracing in _li.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_li", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_li.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    # seed: a point picked on the image that only says which curve is meant
    return L.read_curve(image, at, "fig4", 254, 0.0056)
