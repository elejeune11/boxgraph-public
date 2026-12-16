"""Fig. 4b (p. 7): the open squares (OFF/ON - OFF/ON at infinity, right log ordinate) against pulse
duration at 0 mV. Calibration and marker finding in _fig4b.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4b.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sq, tr = _f.markers(image)
    return _f.points(cal, "right", sq, "open square (OFF:ON excess over its final value, right log ordinate)", 0.0)
