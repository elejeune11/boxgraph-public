"""Fig. 11, above left (PDF p. 16): the BVP (z, x) characteristic of the (x) reduced system, the
N-shaped curve labelled "(x)", z against x. Calibration in _fig11.py. The curve is followed from
the top ink above the x axis in the column of the x = -1 tick (its hump), for x up to 0.6; right
of the crossing with the other curve (x > 1.25) from the lower of the two runs above the x axis
in the column of x = 1.7 (the less steep branch). Near x = 0 (z axis), x = 0.7 to 1.2 (where the
curve runs along the x axis and crosses the other curve) no value is asked."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    cal = F.upper_left(image)
    r = cal["axis_r"][0] - 2
    return F.read_from_seed(image, at, cal, None, None, None, None, segments=[
        (-1.0, "top", 0, r, -1e9, 0.65), (1.7, "bottom", 0, r, 1.25, 1e9)])
