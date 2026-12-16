"""Fig. 4(c), right (PDF p. 6): vessel length after deep-learning segmentation (y, um) against after
active contour (x, um), one filled blue marker per point. The y axis starts at its label 50 (the
frame line); the x limits (about 50 and 135) are not labelled. See _rota.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [60, 80, 100, 120]
Y_LABELS = [50, 60, 70, 80, 90, 100, 110, 120, 130]


def read(image, at):
    cal = F.calibrate_box(image, X_LABELS, Y_LABELS, ends=(False, False, True, False))
    return F.scatter(cal, F.blue(image), dark=F.dark_blue(image))
