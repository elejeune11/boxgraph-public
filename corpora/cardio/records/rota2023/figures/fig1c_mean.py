"""Fig. 1(c) (PDF p. 3): the mean markers above the histogram, by legend entry: muVES (blue, 1, with an error bar), manual (orange, 2, with an error bar), REAVER (green dot, 3, no bar). See _hist.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

X_LABELS = [0, 50, 100, 150]
Y_LABELS = [0, 5, 10, 15, 20, 25, 30, 35]


def read(image, at):
    c = H.calibrate_grid(image, X_LABELS, Y_LABELS)
    return (H.marker(image, c, "blue", 1, "above_bars") + H.marker(image, c, "orange", 2, "above_bars")
            + H.marker(image, c, "green", 3, "above_bars"))
