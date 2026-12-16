"""Fig. 10 (PDF p. 15), HH (u, w) plane for a step of I = -10 uA/cm2, 900 dpi. Calibration by
_plane.calibrate with the w labels 0.4, 0.2, 0, -0.2 (top to bottom, -0.2 at the corner) and the
u labels -50 and 0 right of the w axis, whose column is u = -150 (its label sits under it); the
-100 tick is not found as a stub and is not used. The limit cycle is drawn as a double line
(two close passes); it is read as one line, the interval covering both."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def calibrate(image):
    return P.calibrate(image, yvals=(0.4, 0.2, 0.0, -0.2), xvals=(-50.0, 0.0), x_at_axis=-150.0)


def read(image, at, seed_u, pick, w_from, w_to, close=0):
    return P.read_curve(image, at, seed_u, pick, w_from, w_to, cal=calibrate(image), close=close)
