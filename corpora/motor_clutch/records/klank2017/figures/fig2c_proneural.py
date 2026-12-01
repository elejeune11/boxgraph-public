"""Fig. 2C (PDF p. 5): survival time against normalized CD44 expression of single proneural
patients (blue dots; Phillips et al. 2006 data). Every dot of the colour, x and y read from the
image; the subtype's mean (large diamond) and the dashed linear fit are left out. The subtype
legend boxes along the top are left out. Method and intervals: _kit2.py (read_dots)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 100, 200, 300, 400, 500], "xlabels": [0, 1000, 2000, 3000, 4000, 5000, 6000],
          "yband": [0, 0.2], "rgb": [24, 152, 200], "tol": 50, "open": 9, "min_area": 300,
          "exclude": [[0.0, 0.0, 1.0, 0.035]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_dots(image, at, CONFIG)
