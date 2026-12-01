"""SI Fig. S11a (PDF p. 18): Young's modulus by nanoindentation, box charts left to right non-binding, dynamic, permanent (covalent).  Read by the shared box-chart reader (_box.py):
axes calibrated from the tick marks, matched to the printed y labels [2, 3, 4, 5, 6] (linear)."""
import importlib.util
from pathlib import Path

LABELS = [2, 3, 4, 5, 6]
SCALE = 'linear'
PICKS = [(0, 0, 3.0, 'black'), (0, 1, 2.0, 'red'), (0, 2, 0.0, 'blue')]  # (panel from the left, category from the left, x value, colour)
KW = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, scale=SCALE, **KW)
