"""Fig. 7 (PDF p. 8): extraction against MBF; the solid red line (this study, Eq. 4 / MBF).
Axis labels as printed, lowest first; the top y tick (1) is under the curves' plateau. The solid
red is saturated (R exceeds G and B by over 60); the dotted red bounds are pale and drop out.
Where the red runs over the blue (MBF under about 1) the red is drawn on top. See _lortie.py.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 1, 2, 3, 4]
Y_LABELS = [0, 0.2, 0.4, 0.6, 0.8, 1]
COLOR = "red"


def read(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS, y_top_hidden=True)
    return F.read_line(image, cal, F.hue_mask(image, COLOR), at)
