"""Fig. 7 (PDF p. 14): the upper branch (arrow to the right, through the label ABSOLUTELY
REFRACTORY) of the outermost impulse path of the HH (u, w) state diagram; w against u.
Calibration by _plane.calibrate with the w labels 0.2, 0, -0.2 (top to bottom; the 0.4 tick at
the top of the axis is not found as a stub and is not used; the u axis lies below the -0.2 tick
here, so its row is offered as a candidate and left out by the fit) and
the u labels -100, -50, 0 right of the w axis, whose column is u = -150 (its label sits under it).
Seed: the topmost ink between w = 0.38 and w = 0.3 in the column of u = -60."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    cal = P.calibrate(image, yvals=(0.2, 0.0, -0.2), xvals=(-100.0, -50.0, 0.0), x_at_axis=-150.0)
    return P.read_curve(image, at, -60.0, 0, 0.38, 0.3, cal=cal)
