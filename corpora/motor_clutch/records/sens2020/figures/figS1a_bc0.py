"""Fig. S1(a): the black line (beta_c = 0, slip bonds: the stick-slip boundary of Eq. S3).

x axis r_on: major ticks labelled 5, 10, ..., 25 (the tick at the origin is under the y axis).
y axis alpha_1 bar: major ticks labelled 500, 400, ..., 100 from the top.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    xax, xl, _ = S.calibrate(image, "x", 5.0, 5.0)
    yax, yl, _ = S.calibrate(image, "y", 500.0, -100.0)
    m = S.color_mask(image, "black")
    box = (yl[1] + 25, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, (15.0, 265.0), box)
