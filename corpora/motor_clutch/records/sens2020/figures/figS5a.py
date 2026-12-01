"""Fig. S5(a) (p. 17): f_f bar against v_r bar (axis printed 'v_p bar'), r_on = 10, alpha_1 bar = 500,
drawn in three colours: sticking branch blue, unstable branch red, slipping branch green.

x: major ticks (30 px; minor 18 px) labelled 100, 200, 300, 400; the first major tick, left of
the y axis line, is 0 (the labelled ticks are evenly spaced and extrapolate to it). y: major
ticks labelled 600, 550, 500, 450 from the top (the y axis line is broken behind the
'sticking branch (A)' label). The curve is read on all three colours together; the horizontal
black line at 550 and its dots are not in the mask. Readings avoid the green label, which hides
the curve between about v_r = 310 and 400.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    xax, xl, _ = S.calibrate(image, "x", 0.0, 100.0, major=(26, 34))
    yax, yl, _ = S.calibrate(image, "y", 600.0, -50.0, major=(26, 34))
    a = image[..., :3].astype(int)
    red = (a[..., 0] > 200) & (a[..., 1] < 80) & (a[..., 2] < 80)
    green = (a[..., 1] > 130) & (a[..., 0] < 80) & (a[..., 2] < 80)
    blue = (a[..., 2] > 200) & (a[..., 0] < 80) & (a[..., 1] < 80)
    m = red | green | blue
    # the coloured labels are text, far from the curve where it is read; the trace keeps to the curve
    box = (yl[1] + 6, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, [(100.0, 540.0), (220.0, 530.0)], box)


_ = np
