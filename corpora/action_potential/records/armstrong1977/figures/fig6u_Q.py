"""Fig. 6 upper (p. 8): the open squares (gating charge Q in P2, normalized) against V_m during P1.
Calibration and marker finding in _fig6u.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6u", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6u.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sq, ci = _f.markers(image)
    return _f.points(cal, sq, "open square (Q)")
