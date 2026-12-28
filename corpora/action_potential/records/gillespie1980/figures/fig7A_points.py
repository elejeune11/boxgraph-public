"""Fig. 7A: the open circles (full Na; magnitude), each at its centre; the last stands over the tick 45 beyond the axis break.

Calibration, seeds and method: _panels.py (panel 7A) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "7A")
