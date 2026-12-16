"""Fig. 4(c), left (PDF p. 6): vessel radius after deep-learning segmentation (y, um) against after
active contour (x, um), one filled blue marker per point. The plot's limits (about 18 and 42) are
not labelled: only the labelled inward ticks calibrate. See _rota.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [20, 25, 30, 35, 40]
Y_LABELS = [20, 25, 30, 35, 40]


def read(image, at):
    cal = F.calibrate_box(image, X_LABELS, Y_LABELS, ends=(False, False, False, False))
    return F.scatter(cal, F.blue(image), dark=F.dark_blue(image))
