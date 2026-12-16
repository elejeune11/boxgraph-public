"""Fig. 1(d) (PDF p. 3): total network length with muVES (y, mm) against REAVER (x, mm), one filled
blue marker per image (30 images). The labels below are the printed tick labels, lowest first; the
plot's limits are the first and last labels. See _rota.py for the calibration and the markers."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [5, 10, 15, 20]
Y_LABELS = [5, 10, 15, 20]


def read(image, at):
    cal = F.calibrate_box(image, X_LABELS, Y_LABELS)
    return F.scatter(cal, F.blue(image), dark=F.dark_blue(image))
