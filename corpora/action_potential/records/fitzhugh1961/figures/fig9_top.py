"""Fig. 9 (PDF p. 15): the upper branch (arrow to the right) of the anodal-break impulse path in
the HH (u, w) plane; w against u. Calibration by _plane.calibrate with the w labels 0.2, 0, -0.2
(top to bottom; the u axis lies below the -0.2 tick, so its row is offered as a candidate and
left out by the fit) and the u labels -100, -50, 0 right of the w axis, whose column is u = -150
(its label sits under it). Seed: the topmost ink between w = 0.38 and w = 0.3 in the column of
u = -60."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    cal = P.calibrate(image, yvals=(0.2, 0.0, -0.2), xvals=(-100.0, -50.0, 0.0), x_at_axis=-150.0)
    return P.read_curve(image, at, -60.0, 0, 0.38, 0.3, cal=cal)
