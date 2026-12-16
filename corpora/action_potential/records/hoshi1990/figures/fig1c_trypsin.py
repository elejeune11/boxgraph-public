"""Fig. 1C (p. 2): open-duration tail distribution b, ShB after internal trypsin. Ticks x 0, 5,
10 ms; y 0, 0.5, 1.0. Curve b is the upper of the two lines. See _tail.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_tail", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tail.py"))
_t = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_t)


def read(image, at):
    return _t.read(image, at, "b")
