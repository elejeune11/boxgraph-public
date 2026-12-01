"""SI Fig. S25 (PDF p. 28): the first box (0 uM) of each panel: cell volume, non-binding, dynamic, covalent.  Read by the shared box-chart reader (_box.py):
axes calibrated from the tick marks, matched to the printed y labels [0, 1000, 2000, 3000, 4000] (linear)."""
import importlib.util
from pathlib import Path

LABELS = [0, 1000, 2000, 3000, 4000]
SCALE = 'linear'
PICKS = [(0, 0, 3.0, 'black'), (1, 0, 2.0, 'red'), (2, 0, 0.0, 'blue')]  # (panel from the left, category from the left, x value, colour)
KW = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, scale=SCALE, **KW)
