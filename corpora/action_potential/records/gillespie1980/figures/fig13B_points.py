"""Fig. 13B: the filled circles from the start of the pulse on (time 0 and later), each at its centre; the points were retouched by the authors.

Calibration, seeds and method: _panels.py (panel 13B) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.markers(image, "13B", keep=lambda c, r: c > 478)
