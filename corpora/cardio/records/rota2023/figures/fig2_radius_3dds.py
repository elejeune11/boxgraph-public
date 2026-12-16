"""Fig. 2 (PDF p. 4), Radius column, second row (3D downsampled): the grey histogram bars of vessel radius, 3D downsampled analysis, bar by bar at the bin centres. See _f2.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_f2", Path(__file__).with_name("_f2.py"))
F2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F2)

X_LABELS = [0, 50, 100, 150]
Y_LABELS = [0, 0.2, 0.4]


def read(image, at):
    cal = F2.calibrate(image, X_LABELS, Y_LABELS)
    return F2.bars(image, cal)
