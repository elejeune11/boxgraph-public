"""Shared calibration for the Fig. S5(b) readings (not a reading itself).

Fig. S5(b) (p. 17): cell velocity v_cell (dimensionless) against v_p bar for the three kinds of steady
crawling, r_on = 10, alpha_1 bar = 500. Solid black: type A-C; short-dashed black: A-B (from v_slip);
long-dashed black: B-C (from v_stick). The gray dashed line (v_cell = v_p) and gray verticals are not
in the black mask.
x: major ticks (30 px; minor 18 px) labelled 50, 100, 150; y: major ticks labelled 200, 150, 100, 50
from the top; on both axes the spacing puts 0 at the crossing of the axes, added as a mark.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read_line(image, at, start, dashed=False):
    xax, xl, _ = S.calibrate(image, "x", 50.0, 50.0, major=(26, 34), side=1, extra=[("other_axis", 0.0)])
    yax, yl, _ = S.calibrate(image, "y", 200.0, -50.0, major=(26, 34), side=2, extra=[("other_axis", 0.0)])
    m = S.color_mask(image, "black")
    box = (yl[1] + 6, image.shape[1] - 5, 5, xl[0] - 4)
    if dashed:
        # a dashed line: fit a quadratic over +-40 columns through the full-height runs of the dashes,
        # so a column through a dash end or a gap does not set the value
        note = "dashed line: quadratic fit over +-40 px of full dash runs"
        return S.read_curve(image, at, xax, yax, m, start, box, note, window=40, deg=2)
    return S.read_curve(image, at, xax, yax, m, start, box)
