"""Fig. 4E (PDF p. 7): mean random motility coefficient of each cohort (grey series, right axis):
open markers, a ring of the cohort's hue around a grey centre, with black SEM bars. x is the cohort
number (1 KO blue, 2 WT red, 3 KO+CD44 green, 4 WT+CD44 magenta, the hues of Figs. 2 and 4C).
Method and intervals: _kit.py (read_conditions). CONFIG holds only the printed tick labels of the
right (grey) axis, where it lies, and each cohort's hue."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 2, 4, 6, 8, 10, 12], "yband": [0.6, 1.0], "yside": "right", "ycolour": "grey",
          "kind": "ring", "open": 2, "min_area": 300,
          "series": [[1, "blue"], [2, "red"], [3, "green"], [4, "magenta"]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_conditions(image, at, CONFIG)
