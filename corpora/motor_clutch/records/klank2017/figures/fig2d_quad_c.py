"""Fig. 2D right (PDF p. 5): the coefficient c of the quadratic fit y = a x^2 + b x + c of all human
survival data (weeks), a blue diamond with its 95% confidence interval as black bars. The y axis
labels read 350, 250, 150, 50, -50, 150, 250, 350 (the three lowest without a minus sign); only the
five upper ticks are used in the fit, as in fig2d_lin_c. Method and intervals: _kit2.py
(read_coefficient)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [350, 250, 150, 50, -50, -150, -250, -350], "use": [0, 1, 2, 3, 4],
          "rgb": [24, 152, 200], "tol": 60, "open": 3, "min_area": 200, "outline": 2, "cap_min": 20,
          "line_max": 120}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_coefficient(image, at, CONFIG)
