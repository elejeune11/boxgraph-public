"""Fig. 3 (p. 6): the open circles (OFF:ON for pulses to +50 mV, return to -70 mV), against pulse duration.

Calibration in _fig3.py. Open markers are found as the light interiors they enclose; an interior
filling 64-82% of its bounding box is a circle.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sel = _f.markers(image, "circle")
    return cal["C"].to_points(cal, sel, "open circle (+50 mV)")
