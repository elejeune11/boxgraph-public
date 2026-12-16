"""Fig. 2 (PDF p. 4), Length column, second row (3D downsampled): the right end of the blue mean marker's horizontal error bar, length, 3D downsampled analysis. See _f2.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_f2", Path(__file__).with_name("_f2.py"))
F2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F2)

X_LABELS = [0, 200, 400]
Y_LABELS = [0, 0.1, 0.2]


def read(image, at):
    cal = F2.calibrate(image, X_LABELS, Y_LABELS)
    return F2.marker(image, cal, "blue_thin", "bar_hi")
