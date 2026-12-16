"""Fig. 3B (PDF p. 6): MRRThermo - CFRDoppl against FFR, one open circle per artery (30 printed).

Read by the shared code in _scatter.py (ring-template marker detection). Tick labels matched:
x 0.6, 0.7, 0.8, 0.9, 1.0 (left to right); y -1, 0, 1, 2, 3 (bottom to top).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("debruyne2021_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_points(image, [0.6, 0.7, 0.8, 0.9, 1.0], [-1, 0, 1, 2, 3])
