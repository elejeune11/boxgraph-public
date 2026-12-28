"""Fig. 2B: the open circles (I_Na peak - I_oo, magnitude; 5 msec gap, early times, expanded scales), each at its centre; not the line drawn by eye.

Calibration, seeds and method: _panels.py (panel 2B) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "2B")
