"""Fig. 3A: the open circles (measured, no gap; magnitude), each at its centre: the first, the last of the merged group at the start, and all later ones; the circles merged between those two cannot be told apart and are left out.

Calibration, seeds and method: _panels.py (panel 3A) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "3A")
