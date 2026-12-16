"""Fig. 7 (PDF p. 8): extraction against MBF; the green line (extraction function used by Yoshida
et al. with the net retention model, ref. 3). Same calibration as fig7_red.py; the green is the
pixels whose G exceeds R by over 60. See _lortie.py.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 1, 2, 3, 4]
Y_LABELS = [0, 0.2, 0.4, 0.6, 0.8, 1]
COLOR = "green"


def read(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS, y_top_hidden=True)
    return F.read_line(image, cal, F.hue_mask(image, COLOR), at)
