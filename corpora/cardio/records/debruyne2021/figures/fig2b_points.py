"""Fig. 2B (PDF p. 5): Bland-Altman plot, MRRThermo - MRRDoppl against their mean, one open circle
per artery (30 printed).

Read by the shared code in _scatter.py (ring-template marker detection). Tick labels matched:
x 2, 4, 6 (left to right); y -2, 0, 2 (bottom to top).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("debruyne2021_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_points(image, [2, 4, 6], [-2, 0, 2])
