"""SI Fig. S25, Covalent (PDF p. 28): cell volume box charts at 0 and 15 uM blebbistatin.  Read by
_box_margin.py: y axis calibrated from the tick marks matched to the printed labels 0 ... 4000; the
box lines found in the box margins, clear of the points."""
import importlib.util
from pathlib import Path

LABELS = [0, 1000, 2000, 3000, 4000]
PICKS = [(0, 0.0, 'navy'), (1, 15.0, 'navy')]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box_margin", Path(__file__).with_name("_box_margin.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, n_cats=2)
