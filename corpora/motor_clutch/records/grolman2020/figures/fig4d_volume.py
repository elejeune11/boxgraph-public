"""Fig. 4D (PDF p. 5): cell volume box charts, 3.6 kPa gels, left to right non-binding, dynamic, covalent.  Read by the shared box-chart reader (_box.py):
axes calibrated from the tick marks, matched to the printed y labels [0, 5000, 10000, 15000, 20000, 25000] (linear)."""
import importlib.util
from pathlib import Path

LABELS = [0, 5000, 10000, 15000, 20000, 25000]
SCALE = 'linear'
PICKS = [(0, 0, 3.0, 'black'), (0, 1, 2.0, 'red'), (0, 2, 0.0, 'blue')]  # (panel from the left, category from the left, x value, colour)
KW = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, scale=SCALE, **KW)
