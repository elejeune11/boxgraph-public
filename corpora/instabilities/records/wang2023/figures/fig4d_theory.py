"""Fig. 4(d) (PDF p. 7): wavelength lambda against t, the thick black line 'Theory'.

Calibration: x ticks found at 125, 250, 375, 500 (the axis starts near t = 60); y ticks found at
0.16 and 0.12 (the 0.20 tick is hidden by the legend side, 0.08 is on the frame). The legend
(upper left) is blanked. The insets' thin black frames and leader lines are thinner than the
curve; the longest black run of at least 10 px in a column is taken as the curve."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.0, 0.0, 0.3, 0.2)]


def read(image, at):
    cal = C.Cal(image, [125, 250, 375, 500], [0.12, 0.16])
    return C.curve(image, cal, at, C.color(image, "black"), exclude=LEGEND, min_run=10)
