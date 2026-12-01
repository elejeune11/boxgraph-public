"""Fig. 2C (PDF p. 5): the black curve, the quadratic fit of all the human survival data, read at
given normalized CD44 levels. In the column at x, the black run of the curve's thickness that
continues into the columns 6 px either side; positions where the mean markers' black bars or
outlines also qualify are reported as ambiguous. Method and intervals: _kit2.py (read_black_curve)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 100, 200, 300, 400, 500], "xlabels": [0, 1000, 2000, 3000, 4000, 5000, 6000],
          "yband": [0, 0.2], "max_th": 30, "exclude": [[0.0, 0.0, 1.0, 0.035]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_black_curve(image, at, CONFIG)
