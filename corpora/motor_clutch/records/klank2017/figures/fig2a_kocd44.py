"""Fig. 2A (PDF p. 5): Kaplan-Meier survival of the KO+CD44 cohort (green step curve with squares,
n = 29), read at given times. As fig2a_ko. Method and intervals: _kit2.py (read_steps)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 20, 40, 60, 80, 100], "xlabels": [0, 20, 40, 60, 80, 100, 120, 140, 160],
          "yband": [0, 0.3], "rgb": [0, 216, 56], "tol": 70, "exclude": [[0.56, 0.0, 0.92, 0.42]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_steps(image, at, CONFIG)
