"""Shared reading code for Fig. S7(c) (p. 21), not a reading itself.

Two panels of black dots joined by thin lines: v_front bar against alpha_1 bar (top, r_on = 10) and
against r_on (bottom, alpha_1 bar = 230); in each, the dots above 0 and below 0 are the two kinds of
wave (the record keeps them as two readings).
x: major ticks (24-27 px; minor 14-16 px), labelled 500, 1000, ..., 3000 (top) and 20, 40, ..., 120
(bottom) from the first; the axes cross at x = 0, which the spacing confirms, added as a mark.
y: the 0 tick is under the x axis line; every major tick is numbered by whole spacings from the x
axis (5 per spacing: labels 5, -5, -10 top; 10, 5, -5, -10 bottom).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read_panel(image, first, step, sign):
    xax, xl, _ = S.calibrate(image, "x", first, step, major=(20, 30), side=1, extra=[("other_axis", 0.0)])
    yax, yl = S.y_from_xaxis(image, xl, 5.0, (20, 30))
    return S.dots(image, xax, yax, yl, rad=9, sign=sign)
