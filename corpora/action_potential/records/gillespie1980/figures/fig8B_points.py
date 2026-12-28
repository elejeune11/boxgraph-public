"""Fig. 8B: the open circles (calculated, small current and series resistance; magnitude), each at its centre; the last stands over the tick 30 beyond the axis break.

Calibration, seeds and method: _panels.py (panel 8B) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "8B")
