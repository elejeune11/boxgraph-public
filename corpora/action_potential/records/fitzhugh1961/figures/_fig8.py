"""Fig. 8 (PDF p. 14), HH (u, w) plane near rheobase, 900 dpi. Calibration by _plane.calibrate with
the w labels 0.2, 0, -0.2 (top to bottom, -0.2 at the corner; the 0.4 tick at the top of the axis
is not found as a stub and is not used) and the u labels -100, -50, 0 right of the w axis, whose
column is u = -150 (its label sits under it)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def calibrate(image):
    return P.calibrate(image, yvals=(0.2, 0.0, -0.2), xvals=(-100.0, -50.0, 0.0), x_at_axis=-150.0)


def read(image, at, seed_u, pick, w_from, w_to, close=0):
    return P.read_curve(image, at, seed_u, pick, w_from, w_to, cal=calibrate(image), close=close)
