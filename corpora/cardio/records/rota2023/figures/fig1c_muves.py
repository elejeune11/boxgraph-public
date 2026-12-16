"""Fig. 1(c) (PDF p. 3): radius histogram of one image, the muVES bars (blue, first series). Calibrated on the frame and grid lines (H.calibrate_grid). See _hist.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

X_LABELS = [0, 50, 100, 150]
Y_LABELS = [0, 5, 10, 15, 20, 25, 30, 35]


def read(image, at):
    return H.bars(image, H.calibrate_grid(image, X_LABELS, Y_LABELS))[0]
