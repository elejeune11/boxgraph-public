"""Fig. 3 (p. 6): the open squares (OFF:ON for pulses to +10 mV, return to -70 mV), against pulse duration.

Calibration in _fig3.py. Open markers are found as the light interiors they enclose; an interior
whose area fills at least 82% of its bounding box is a square (a circle's fills about 79%).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sel = _f.markers(image, "square")
    return cal["C"].to_points(cal, sel, "open square (+10 mV)")
