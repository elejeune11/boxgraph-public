"""Fig. 2B (PDF p. 5): median survival of each cohort (large markers of the cohort's hue with black
outlines and black SEM bars; the small dots of the same hue are single animals, removed by an
opening wider than a dot). x is the cohort number (1 KO blue, 2 WT red, 3 KO+CD44 green, 4 WT+CD44
magenta, as in the legend). The KO marker sits on the y axis line, which is bridged. Method and
intervals: _kit.py (read_conditions). CONFIG holds only the printed tick labels, where the y axis
lies, each cohort's hue and where the legend is (left out)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [20, 40, 60, 80, 100, 120, 140], "yband": [0, 0.4], "axis_gap": 200,
          "kind": "solid", "cap_min": 24, "open": 18, "min_area": 3000, "exclude": [[0.92, 0.25, 1.0, 0.5]],
          "series": [[1, "blue"], [2, "red"], [3, "green"], [4, "magenta"]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_conditions(image, at, CONFIG)
