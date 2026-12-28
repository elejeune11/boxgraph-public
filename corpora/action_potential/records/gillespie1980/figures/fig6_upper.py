"""Fig. 6, upper scale: the filled circles of the flat series, against the upper abscissa (0-3 msec), magnitude: the early points of the lower series replotted.

Calibration, seeds and method: _panels.py (panel 6u) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "6u", keep=lambda c, r: r < 731 + 0.105 * (c - 508))
