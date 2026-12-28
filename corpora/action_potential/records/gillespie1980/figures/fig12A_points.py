"""Fig. 12A: the open circles, each at its centre, except the one hidden between those at 0 and 100 usec (50 usec, by the legend), which cannot be told apart; not the dotted regression line.

Calibration, seeds and method: _panels.py (panel 12A) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "12A")
