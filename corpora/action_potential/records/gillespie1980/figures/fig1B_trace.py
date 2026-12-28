"""Fig. 1, trace B: the oscilloscope trace during the 3 msec test pulse, at the centre of the stroke; time from the left end of the trace's own 3-msec bar.

Calibration, seeds and method: _panels.py (panel 1B) and _common.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_panels_g80", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_panels.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)


def read(image, at):
    return _p.trace(image, at, "1B")
