"""Fig. 2D right (PDF p. 5): the coefficient a of the quadratic fit y = a x^2 + b x + c of all human
survival data (weeks per unit of normalized CD44 squared), a blue diamond with its 95% confidence
interval as black bars. The panel's y axis: 0.0001, 0.00005, 0, -0.00005, -0.0001. Method and
intervals: _kit2.py (read_coefficient)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0.0001, 0.00005, 0, -0.00005, -0.0001], "rgb": [24, 152, 200], "tol": 60, "open": 3,
          "min_area": 200, "outline": 2, "cap_min": 20, "line_max": 120}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_coefficient(image, at, CONFIG)
