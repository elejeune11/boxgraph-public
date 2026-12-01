"""Fig. 5C-E (PDF p. 6): the first box (no blebbistatin) of each of panels C (non-binding), D (dynamic), E (covalent): cell aspect ratio.  Read by the shared box-chart reader (_box.py):
axes calibrated from the tick marks, matched to the printed y labels [0, 1, 2, 3, 4, 5, 6, 7] (linear)."""
import importlib.util
from pathlib import Path

LABELS = [0, 1, 2, 3, 4, 5, 6, 7]
SCALE = 'linear'
PICKS = [(0, 0, 3.0, 'grey'), (1, 0, 2.0, 'red'), (2, 0, 0.0, 'blue')]  # (panel from the left, category from the left, x value, colour)
KW = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, scale=SCALE, **KW)
