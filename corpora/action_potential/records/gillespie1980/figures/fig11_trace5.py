"""Fig. 11, trace 5: the dots of the record during the test pulse; no time bar is drawn: zero is the capacity transient (the highest dot) and the last dot is 5 msec, as the legend says that a trace shows the first 5 msec of the test pulse.

Calibration, seeds and method: _panels.py (panel 11) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.record11(image, at, 5)
