"""SI Fig. S24, left panel '0 microM' (PDF p. 28): focal adhesion volume box charts, left to right
non-binding, dynamic, covalent, log axis.  Read by _box_margin.py: y axis calibrated from the
tick marks matched to the printed labels 0.01, 0.1, 1, 10, 100 (log10); the box lines found in the
box margins, clear of the points.  x = category position as in Fig. 5B (0 covalent, 2 dynamic,
3 non-binding)."""
import importlib.util
from pathlib import Path

LABELS = [0.01, 0.1, 1, 10, 100]
PICKS = [(0, 3.0, 'black'), (1, 2.0, 'red'), (2, 0.0, 'navy')]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box_margin", Path(__file__).with_name("_box_margin.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, LABELS, PICKS, n_cats=3, scale="log10")
