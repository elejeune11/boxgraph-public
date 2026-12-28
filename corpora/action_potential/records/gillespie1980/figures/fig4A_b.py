"""Fig. 4A, record b: the dots of record b (0.4 msec conditioning pulse) during the test pulse; not read near the crossing with a (1.0 to 1.7 msec).

Calibration, seeds and method: _panels.py (panel 4A) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.trace(image, at, "4A_b")
