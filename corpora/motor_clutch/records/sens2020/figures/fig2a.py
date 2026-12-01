"""Shared calibration for the Fig. 2A readings (not a reading itself).

Fig. 2A (p. 3): the stick-slip boundaries in {r_on, alpha_1 bar}.

Axes calibrated from their major ticks (the 21-px strokes; minor ones are 12-13 px):
x r_on labelled 5, 10, 15, 20 from the first major tick, y alpha_1 bar labelled 400, 300, 200
under the 2nd-4th major ticks from the top, so the topmost major tick is 500.
Curves: black (k_sigma -> 0) and three gray lines (k_sigma = 1, 5, 10 from the lowest up),
picked by colour and by a start point near the line wanted.
Used by fig2a_k0.py, fig2a_k1.py, fig2a_k5.py, fig2a_k10.py.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

GRAY_LINE = (147, 149, 152)   # the gray curves (the axes are darker, 128-133)


def read_line(image, at, color, start):
    xax, xl, _ = S.calibrate(image, "x", 5.0, 5.0, major=(18, 25))
    yax, yl, _ = S.calibrate(image, "y", 500.0, -100.0, major=(18, 25))
    m = S.color_mask(image, color, tol=15.0) if color != "black" else S.color_mask(image, "black")
    box = (yl[1] + 15, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, start, box)
