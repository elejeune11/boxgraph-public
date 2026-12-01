"""Fig. 5H (PDF p. 6): YAP nuclear/cytoplasmic ratio box charts, non-binding gel, at 0, 5 and 15 uM blebbistatin (left to right); the 5 uM box is left out: its outline is a near-white tint hidden behind the points.  Read by the shared box-chart reader (_box.py):
axes calibrated from the tick marks, matched to the printed y labels [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0] (linear)."""
import importlib.util
from pathlib import Path

LABELS = [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
SCALE = 'linear'
PICKS = [(0, 0, 0.0, 'pale'), (0, 2, 15.0, 'pale')]  # (panel from the left, category from the left, x value, colour)
KW = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, scale=SCALE, **KW)
