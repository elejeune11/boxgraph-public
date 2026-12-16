"""Fig. 2 (p. 5): peak sodium current in tetrodotoxin 3 x 10^-8 gm/ml, the filled circles
(dotted line). See _fig2.py for the calibration and the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.points(image, "circle", "filled", "INa in TTX", pad=3.0)
