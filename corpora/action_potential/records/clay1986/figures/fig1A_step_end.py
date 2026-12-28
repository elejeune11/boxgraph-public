"""Fig. 1 A (p. 2): the current of the pulse records where each of the four tails begins, against the time from the start of the pulse
Calibration and tracing are in _fig1.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.step_ends(image, "A")
