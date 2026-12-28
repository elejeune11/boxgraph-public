"""Fig. 6, lower scale: the filled circles of the steep series, against the lower abscissa (0-35 msec), magnitude; the first circle is shared with the other series.

Calibration, seeds and method: _panels.py (panel 6) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "6", keep=lambda c, r: r > 731 + 0.105 * (c - 508) or c < 515)
