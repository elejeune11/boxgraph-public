"""Fig. 4E (PDF p. 7): median survival of each cohort (black series, left axis): filled markers of the
cohort's hue with black outlines and black SEM bars. x is the cohort number (1 KO blue, 2 WT red,
3 KO+CD44 green, 4 WT+CD44 magenta). The KO marker sits on the y axis line, which is bridged.
Method and intervals: _kit.py (read_conditions). CONFIG holds only the printed tick labels of the
left axis, where it lies, and each cohort's hue."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [20, 30, 40, 50, 60, 70, 80], "yband": [0, 0.4], "axis_gap": 200,
          "kind": "solid", "open": 3, "min_area": 600,
          "series": [[1, "blue"], [2, "red"], [3, "green"], [4, "magenta"]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_conditions(image, at, CONFIG)
