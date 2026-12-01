"""Fig. 2C (PDF p. 5): mean normalized CD44 expression of each subtype (the x position of the large
diamonds, with their horizontal black SEM bars; x of the reading = subtype 1 proneural blue,
2 proliferative red, 3 mesenchymal green; the value is on the figure's x axis). Method and
intervals: _kit2.py (read_means, want 'x')."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 100, 200, 300, 400, 500], "xlabels": [0, 1000, 2000, 3000, 4000, 5000, 6000],
          "yband": [0, 0.2], "want": "x", "tol": 50, "open": 9, "min_area": 3000, "outline": 6,
          "cap_min": 25, "line_max": 120, "exclude": [[0.0, 0.0, 1.0, 0.035]],
          "series": [[1, [24, 152, 200]], [2, [232, 88, 88]], [3, [168, 200, 104]]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_means(image, at, CONFIG)
