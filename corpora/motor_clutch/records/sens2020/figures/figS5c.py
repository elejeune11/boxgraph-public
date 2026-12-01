"""Shared calibration for the Fig. S5(c) readings (not a reading itself).

Fig. S5(c) (p. 17): regions of the {alpha_1 bar, v_p bar} plane, r_on = 10, alpha_1 bar = 500 in (a,b).
x alpha_1 bar: major ticks (30 px; minor 18 px) labelled 300, 400, ..., 800 from the first one;
y v_p bar: major ticks labelled 350, 300, ..., 50 from the top (the axes cross at v_p bar = 0, in
line with the spacing). The two black lines are v_stick (upper, arrow 'v_stick') and v_slip
(lower, arrow 'v_slip'); they meet near alpha_1 bar = 222 where Eq. 3 stops being non-monotonic.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read_line(image, at, start):
    xax, xl, _ = S.calibrate(image, "x", 300.0, 100.0, major=(26, 34))
    yax, yl, _ = S.calibrate(image, "y", 350.0, -50.0, major=(26, 34), extra=[("other_axis", 0.0)])
    m = S.color_mask(image, "black")
    box = (yl[1] + 6, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, start, box)
