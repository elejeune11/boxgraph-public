"""Fig. 13 (p. 16), main panel: the open circles of curve A (0.63 ms after the step), axon 41, 3.8 degC.

Calibration in _fig13.py (as fig13_B_points). Open circles are found as the white holes their rings
enclose (13-19 px, nearly square; the holes of the digits 6, 8, 9 and 0 are smaller or elongated).
Circles cut by the abscissa near the origin lose their hole and are not read here; the inset
(fig13_inset_A_points) reads that region tenfold.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("fig13_B_points", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig13_B_points.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)
_f = _b._f


def read(image, at):
    cal, inside = _b.main_panel(image)
    pts = _f.open_circles(cal["dark"], inside)
    return _f.readings(cal, pts, "open circle (curve A)")
