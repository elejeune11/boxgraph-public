"""Fig. 4E (PDF p. 7): relative CD44 of each cohort, the x position of its survival marker (black
series, filled markers), with its horizontal bar. x of the reading = cohort 1 KO blue, 2 WT red,
3 KO+CD44 green, 4 WT+CD44 magenta; the value is on the figure's x axis (ticks 0, 4, 8, 12). The
marker is found as in fig4e_survival (_kit.py); the bar's ends are its caps (_kit2._cap_column).
Method and intervals: _kit2.py (read_cohort_x)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [20, 30, 40, 50, 60, 70, 80], "xlabels": [0, 4, 8, 12], "yband": [0, 0.4], "axis_gap": 200,
          "kind": "solid", "open": 3, "min_area": 600,
          "series": [[1, "blue"], [2, "red"], [3, "green"], [4, "magenta"]], "error_bars": False,
          "outline": 10, "cap_h": [45, 75], "search": 200}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_cohort_x(image, at, CONFIG)
