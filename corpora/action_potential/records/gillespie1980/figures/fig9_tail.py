"""Fig. 9: the dots of the current after repolarization to -93 mV, time from the start of the 1 msec pulse; not the dotted zero line.

Calibration, seeds and method: _panels.py (panel 9) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.trace(image, at, "9_tail")
