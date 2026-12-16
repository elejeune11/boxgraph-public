"""Fig. 13 (p. 16), main panel: the filled circles of curve B ('steady state'), axon 41, 3.8 degC.

Calibration in _fig13.py: x ticks every 10 mV (labels -150 ... +100, every fifth tick), y ticks every
100 uA/cm2 (labels -500 ... -3500 below the abscissa, +500 above it), oblique axes. The filled circles
are what survives an opening with a 17 px disk (lines and letters are thinner). Excluded: the inset
(right of the ordinate and more than 25 px above the abscissa) and anything below the last y tick by
more than two tick steps (the legend). Near the origin several dots sit on the abscissa and merge with
it; those that survive are read, but the inset (fig13_inset_B_points) reads that region tenfold.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def main_panel(image):
    cal = _f.calibrate(image, y_step=100.0, extra=3)
    bottom = float(max(cal["yt_px"])) + 2 * 60

    def inside(c, r):
        if c > cal["oc"] + 40 and r < cal["or"] - 25:
            return False
        return r < bottom

    return cal, inside


def read(image, at):
    cal, inside = main_panel(image)
    pts = _f.filled_dots(cal["dark"], inside)
    return _f.readings(cal, pts, "filled circle (curve B)")
