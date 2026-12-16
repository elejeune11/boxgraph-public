"""Fig. 10a (p. 14): the open circles (charge A after a 0.6-ms activating pulse, right ordinate, e/um^2;
the scale is translated vertically) against V_m of the second pulse. Calibration in _fig10.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sq, ci = _f.markers(image, "a")
    return _f.points(cal, "right", ci, "open circle (A, right ordinate)")
