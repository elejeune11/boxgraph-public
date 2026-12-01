"""Notched box plots of speed and persistence (Figs. 4D, 8C, 8D, S4): the median of each box,
read by `read_boxes` in _kit.py (median at the notch waist; quartiles in the note).
x is the box index left to right: 1 soft, 2 medium, 3 stiff (or 1 control, 2 CK-666)."""
import importlib.util
from pathlib import Path


def read_boxes(image, ylabels, n, sat=80, axis_frac=0.5):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = {"ylabels": ylabels, "n_boxes": n, "xs": list(range(1, n + 1)), "sat": sat, "axis_frac": axis_frac}
    return m.read_boxes(image, cfg)
