"""Fig. 11, above left (PDF p. 16): the BVP (z, x) characteristic of the complete (x, y) system, the
rising curve labelled "(x, y)", z against x. Calibration in _fig11.py. The curve is followed from
the ink below the x axis in the column of the x = -1 tick (the first run from 40 px below the
axis, past the tick itself, to 700 px, so above the HH panel below), for x up to 1.0; right of the crossing with the
other curve (x > 1.25) from the upper of the two runs above the x axis in the column of x = 1.7
(the steeper branch). Where it crosses a dashed line or an axis, no value is read."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    cal = F.upper_left(image)
    r = cal["axis_r"][1]
    return F.read_from_seed(image, at, cal, None, None, None, None, segments=[
        (-1.0, "top", r + 40, r + 700, -1e9, 1.05), (1.7, "top", 0, cal["axis_r"][0] - 2, 1.25, 1e9)])
