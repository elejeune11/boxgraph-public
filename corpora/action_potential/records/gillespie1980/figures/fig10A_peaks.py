"""Fig. 10A: the peak of the current in each small record (magnitude) at the conditioning-pulse duration printed under it; the last control is fig10A_last.

Calibration, seeds and method: _panels.py (panel 10A) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.peaks(image, "10A")
