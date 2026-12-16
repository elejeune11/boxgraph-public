"""Fig. 2A (PDF p. 5): MRRDoppl against MRRThermo, one open circle per artery (30 printed).

Read by the shared code in _scatter.py (ring-template marker detection). Tick labels matched:
x 2, 4, 6, 8 (left to right); y 2, 4, 6, 8 (bottom to top).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("debruyne2021_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_points(image, [2, 4, 6, 8], [2, 4, 6, 8])
