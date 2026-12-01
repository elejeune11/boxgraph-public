"""Shared calibration for the Fig. 2B readings (not a reading itself).

Fig. 2B (p. 3): f_f bar against v_r bar from Eq. 3, r_on = 5, alpha_1 bar = 150 (gray) and 450 (black).
x v_r bar: two major ticks (20 px) labelled 100 and 200; y f_f bar: two major ticks labelled 250
and 150 (the tick of the "50" label is hidden where the gray curve rises along the y axis). On both
axes the spacing of the two labelled ticks puts 0 at the crossing of the axes (to 1 px), so the
crossing is added as a third mark. The dashed construction lines and the three dots are black too:
readings avoid their columns (v_slip, v_stick and the dots).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

GRAY_LINE = (147, 149, 152)


def read_line(image, at, color, start):
    xax, xl, _ = S.calibrate(image, "x", 100.0, 100.0, major=(18, 24), extra=[("other_axis", 0.0)])
    yax, yl, _ = S.calibrate(image, "y", 250.0, -100.0, major=(18, 24), extra=[("other_axis", 0.0)])
    m = S.color_mask(image, "black") if color == "black" else S.color_mask(image, color, tol=15.0)
    box = (yl[1] + 6, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, start, box)
