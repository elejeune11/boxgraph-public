"""Fig. 4(b), right (PDF p. 6): the bar lo end of the horizontal error bar of each mean marker, DL (blue, 1) and AC (orange, 2). See _hist.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

X_LABELS = [-100, 0, 100, 200, 300, 400, 500]
Y_LABELS = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45]


def cal(image):
    return H.F.calibrate_box(image, X_LABELS, Y_LABELS, ends=(True, True, True, False), x_top=True, y_every="high", line_thr="neutral")


def read(image, at):
    c = cal(image)
    return H.marker(image, c, "blue", 1, "above_bars", "bar_lo") + H.marker(image, c, "orange", 2, "above_bars", "bar_lo")
