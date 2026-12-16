"""Fig. 8 (p. 11): the open circles (charge in the fast component of the I_g tail at -150 mV), against
the duration of the pulse to 0 mV. Calibration and marker finding in _fig8.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, ms = _f.open_circles(image)
    return cal["C"].to_points(cal, ms, "open circle (fast tail component)")
