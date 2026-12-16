"""Fig. 1(c) (PDF p. 3): the bar hi end of the horizontal error bar of each mean marker, muVES (blue, 1) and manual (orange, 2). See _hist.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

X_LABELS = [0, 50, 100, 150]
Y_LABELS = [0, 5, 10, 15, 20, 25, 30, 35]


def read(image, at):
    c = H.calibrate_grid(image, X_LABELS, Y_LABELS)
    return H.marker(image, c, "blue", 1, "above_bars", "bar_hi") + H.marker(image, c, "orange", 2, "above_bars", "bar_hi")
