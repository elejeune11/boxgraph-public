"""Fig. S6(c) (p. 18): the black curve, cell velocity v_cell bar against v_p bar in the steady crawling
regime of the cell with internal friction (Eq. S24; r_on = 10 per the Fig. S6 caption).

x v_p bar: major ticks (37 px; minor 21 px) labelled 50, 100, 150; y v_cell bar: major ticks labelled
150, 100, 50 from the top. On both axes the tick spacing puts 0 at the crossing of the axes (to 1 px),
added as a mark. The gray straight line (v_cell = v_p) is not in the black mask.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    xax, xl, _ = S.calibrate(image, "x", 50.0, 50.0, major=(32, 42), extra=[("other_axis", 0.0)])
    yax, yl, _ = S.calibrate(image, "y", 150.0, -50.0, major=(32, 42), extra=[("other_axis", 0.0)])
    m = S.color_mask(image, "black")
    box = (yl[1] + 6, image.shape[1] - 5, 5, xl[0] - 4)
    return S.read_curve(image, at, xax, yax, m, [(60.0, 57.0), (140.0, 140.0)], box)
