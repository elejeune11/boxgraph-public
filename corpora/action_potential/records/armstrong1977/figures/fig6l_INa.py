"""Fig. 6 lower (p. 8): the open circles (peak I_Na in P2, normalized; left ordinate) against the
recovery interval at -70 mV. Calibration and marker finding in _fig6l.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6l", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6l.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, ope, fil = _f.markers(image)
    return _f.points(cal, "left", ope, "open circle (I_Na, left ordinate)")
