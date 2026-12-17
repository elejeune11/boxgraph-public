"""Figs. S1c and S2b: marginal model posteriors p(Mi|xo) of the six additive-model components, x = 1..6
(l1, l2, q, sin, n1, n2, the tick marks below the axis). One marker of each colour per component:
grey prior, red reference posterior, blue SBMI posterior (markers drawn with a ring and a fill of nearby
shades: the colour is the middle of the two, with a tolerance covering both)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

INK = {"grey": (140, 140, 140), "red": (217, 58, 58), "blue": (62, 138, 190)}
YLAB = {"S1c": [0.0, 0.25, 0.5, 0.75, 1.0], "S2b": [0.0, 0.5, 1.0]}


def read_panel(image, panel, ink):
    return L.read_dots(image, YLAB[panel], INK[ink], 6, tol=45, min_area=300, what=f"{ink} marker")
