"""Fig. 9b (p. 12): the open squares (OFF:ON for pulses from -140 mV to 0 mV), against pulse duration.

Calibration and marker finding in _fig9b.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig9b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig9b.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sq, ci = _f.markers(image)
    return _f.points(cal, sq, "open square (from -140 mV)")
