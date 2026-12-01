"""Fig. 3B, top left panel (p. 4): the solid black curve, cell velocity v_cell bar against v_p bar in the
steady crawling state (r_on = 10, alpha_1 bar = 500, k_sigma bar = 10).

x: major ticks (15 px; minor 9 px) labelled 50, 100, 150; the x axis is searched below the gray rule
that separates the panels at the top of the crop. y: ticks (15 px) labelled 150, 100, 50 from the top,
and a tick at the axis crossing that their spacing puts at 0. On x the crossing is also 0 (added as a
mark). The black dots (1)-(3), the labels and the dashed branches are avoided by the starts and the
reading positions (the dot (2) sits near v_p = 112).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    h, w = image.shape[:2]
    region = (int(0.2 * h), h, 0, int(0.9 * w))
    xax, xl, _ = S.calibrate(image, "x", 50.0, 50.0, major=(13, 18), side=1, region=region,
                             extra=[("other_axis", 0.0)])
    yax, yl, _ = S.calibrate(image, "y", 150.0, -50.0, major=(13, 18), side=2)
    m = S.color_mask(image, "black")
    box = (yl[1] + 6, int(0.92 * w), int(0.2 * h), xl[0] - 4)
    return S.read_curve(image, at, xax, yax, m, [(95.0, 90.0), (140.0, 123.0)], box)
