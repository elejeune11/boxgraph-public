"""Fig. S6(b) (p. 18): f_s/(alpha_1 v_beta) against v_r bar, the substrate force of stochastic linkers only.

x v_r bar: major ticks (26 px; minor 16 px) labelled 50, 100, ..., 250 from the first one; y: major
ticks labelled 1.0, 0.8, ..., 0.2 from the top. On both axes the even tick spacing puts 0 at the
crossing of the axes (to 1 px), which is added as a mark. The curve is the solid black line; the
dotted vertical line at v_r* is also black, so no reading is taken in its column.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    xax, xl, _ = S.calibrate(image, "x", 50.0, 50.0, major=(22, 30), extra=[("other_axis", 0.0)])
    yax, yl, _ = S.calibrate(image, "y", 1.0, -0.2, major=(22, 30), extra=[("other_axis", 0.0)])
    m = S.color_mask(image, "black")
    box = (yl[1] + 6, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, [(10.0, 1.1), (100.0, 0.85)], box)
