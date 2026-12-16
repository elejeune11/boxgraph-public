"""Fig. 4(b) (PDF p. 6), length (um) histogram: the DL bars (occurrences, %). See _hist.py."""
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
    return H.bars(image, cal(image))[0]
