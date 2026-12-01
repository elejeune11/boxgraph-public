"""SI Fig. S21 (bottom row) (PDF p. 26): the middle box (3.6 kPa) of each panel: cell volume, non-binding, dynamic, covalent.  Read by the shared box-chart reader (_box.py):
axes calibrated from the tick marks, matched to the printed y labels [0, 500, 1000, 1500, 2000, 2500, 3000] (linear)."""
import importlib.util
from pathlib import Path

LABELS = [0, 500, 1000, 1500, 2000, 2500, 3000]
SCALE = 'linear'
PICKS = [(0, 1, 3.0, 'black'), (1, 1, 2.0, 'red'), (2, 1, 0.0, 'blue')]  # (panel from the left, category from the left, x value, colour)
KW = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, scale=SCALE, **KW)
