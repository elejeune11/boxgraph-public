"""Fig. 10b (p. 14): the open squares (ON charge, left ordinate, e/um^2) against V_m of the test pulse.
Calibration and marker refinement in _fig10.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sq, ci = _f.markers(image, "b")
    return _f.points(cal, "left", sq, "open square (ON, left ordinate)")
