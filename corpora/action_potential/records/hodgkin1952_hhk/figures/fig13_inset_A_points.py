"""Fig. 13 (p. 16), inset: the open circles of curve A (0.63 ms) near the origin, tenfold vertical
scale. Calibration as fig13_inset_B_points. Open circles are found as the white holes their rings
enclose; a circle whose hole is cut by an axis or by an overlapping dot is not found.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("fig13_inset_B_points", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig13_inset_B_points.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)
_f = _b._f


def read(image, at):
    cal, inside = _b.inset_panel(image)
    pts = _f.open_circles(cal["dark"], inside)
    return _f.readings(cal, pts, "open circle (curve A, inset)")
