"""Fig. 2B (PDF p. 5): survival of single WT+CD44 animals (small magenta diamonds; n = 20). As
fig2b_animals_ko. Method and intervals: _kit2.py (read_dots)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [20, 40, 60, 80, 100, 120, 140], "xlabels": [0, 4, 8, 12], "yband": [0, 0.4], "axis_gap": 200,
          "rgb": [255, 0, 170], "tol": 60, "open": 6, "min_area": 150, "bridge": 8, "big": 4.5,
          "exclude": [[0.92, 0.0, 1.0, 1.0]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_dots(image, at, CONFIG)
