"""Fig. 4(c) (PDF p. 7): stretching energy U_S (red) and bending energy U_B (blue) against t,
from the numerical simulation of Fig. 4.

Calibration (_common.Cal): x ticks found at 125, 250, 375 (0 and 500 lie on the frame); all ticks
found are used (major_x=False: the x ticks are drawn shorter on one side). y ticks found at
1..6 x 10^-8 (0 and 7 on the frame). The legend (lower right) is blanked. The curve is the longest
run of its colour in a column (the dashed t_c line is black and not taken)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.55, 0.55, 0.85, 0.75)]


def read_colour(image, at, kind):
    cal = C.Cal(image, [125, 250, 375], [1e-8, 2e-8, 3e-8, 4e-8, 5e-8, 6e-8], major_x=False)
    return C.curve(image, cal, at, C.color(image, kind), exclude=LEGEND)
