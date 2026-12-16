"""Fig. 7 (PDF p. 8): extraction against MBF; the blue line (extraction function reported by
Schelbert, ref. 49). Same calibration as fig7_red.py; the blue is the pixels whose B exceeds R
and G by over 60. Under MBF of about 1 the red line is drawn over the blue, so only MBF of 1 and
above is read. See _lortie.py.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 1, 2, 3, 4]
Y_LABELS = [0, 0.2, 0.4, 0.6, 0.8, 1]
COLOR = "blue"


def read(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS, y_top_hidden=True)
    return F.read_line(image, cal, F.hue_mask(image, COLOR), at)
