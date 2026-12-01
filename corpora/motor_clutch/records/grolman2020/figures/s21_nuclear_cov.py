"""SI Fig. S21 top row, Covalent (PDF p. 26): nuclear aspect ratio box charts at 1.1, 3.6 and
8.0 kPa.  Read by _box_margin.py: y axis calibrated from the tick marks matched to the printed
labels 1 ... 7 (this panel's axis starts below 1 and has no 0 label); the box lines found in the
box margins, clear of the points."""
import importlib.util
from pathlib import Path

LABELS = [1, 2, 3, 4, 5, 6, 7]
PICKS = [(0, 1.1, 'navy'), (1, 3.6, 'navy'), (2, 8.0, 'navy')]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box_margin", Path(__file__).with_name("_box_margin.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, n_cats=3)
