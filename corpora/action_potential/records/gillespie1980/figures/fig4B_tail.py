"""Fig. 4B: the calculated current after the end of the test pulse, curves a and b together (they cannot be told apart).

Calibration, seeds and method: _panels.py (panel 4B) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.trace(image, at, "4B_tail")
