"""Fig. 10 (p. 13), inset: the open circles near the origin drawn with a tenfold vertical scale.
Same 900 dpi crop as fig10_points.

Calibration with _fig13.py restricted to the inset's box: its own axes are the darkest row and column
inside the box; x ticks every 10 mV (labels -30 and +30 mV on the third tick either side), y ticks
every 10 uA/cm2 (labels +10, +20, +30 above the abscissa, -10 below). Circles as in fig10_points;
two circles that touch near -7 mV share one merged hole and are not read.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("fig10_points", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig10_points.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
_f = _m._f


def read(image, at):
    cal = _f.calibrate(image, y_step=10.0, x_step=10.0, box=_m.INSET_BOX, extra=4)
    c0, r0, c1, r1 = _m.INSET_BOX

    def inside(c, r):
        return c0 <= c <= c1 and r0 <= r <= r1

    return _f.readings(cal, _m.circles(cal["dark"], inside), "open circle (inset)")
