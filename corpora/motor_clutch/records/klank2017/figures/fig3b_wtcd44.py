"""Fig. 3B (PDF p. 6): mean integrated BLI signal of the WT+CD44 cohort (magenta circles, +-SEM) in
the two time windows, days 19-25 (x = 1) and 26-32 (x = 2). As fig3b_ko. Method and intervals:
_kit2.py (read_log_markers)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [5, 6, 7, 8], "yband": [0, 0.3], "rgb": [255, 0, 170], "tol": 60, "open": 2,
          "min_area": 800, "outline": 6, "cap_min": 20, "line_max": 120, "exclude": [[0.9, 0.0, 1.0, 1.0]],
          "legend": [0.9, 0.0, 1.0, 1.0]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_log_markers(image, at, CONFIG)
