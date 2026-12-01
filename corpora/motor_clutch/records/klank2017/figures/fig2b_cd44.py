"""Fig. 2B (PDF p. 5): relative CD44 expression of each cohort, the x position of its large median
marker, with its horizontal bar (median +- coefficient of variation/sqrt 2, as the legend says).
x of the reading = cohort 1 KO blue, 2 WT red, 3 KO+CD44 green, 4 WT+CD44 magenta; the value is on
the figure's x axis (ticks 0, 4, 8, 12). The marker is found as in fig2b_survival (_kit.py); the
bar's ends are its caps, found by _kit2._cap_column. Method and intervals: _kit2.py
(read_cohort_x)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [20, 40, 60, 80, 100, 120, 140], "xlabels": [0, 4, 8, 12], "yband": [0, 0.4], "axis_gap": 200,
          "kind": "solid", "cap_min": 24, "open": 18, "min_area": 3000, "exclude": [[0.92, 0.25, 1.0, 0.5]],
          "series": [[1, "blue"], [2, "red"], [3, "green"], [4, "magenta"]], "error_bars": False,
          "outline": 10, "cap_h": [30, 60], "search": 160}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_cohort_x(image, at, CONFIG)
