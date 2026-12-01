"""Fig. 4D (PDF p. 7): histogram of single-cell random motility coefficients, KO cohort (dark blue
bars, n = 49). x = the bin's printed label (2.4, 4.8, 7.2, 9.6 um^2/hr; '12+' read as 12). Each bin
is the interval between two x ticks; the cohort's bar is the run of its colour standing on the axis.
The legend is left out. Method and intervals: _kit2.py (read_bar_categories)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 0.2, 0.4, 0.6, 0.8, 1.0], "yband": [0, 0.3], "bins": [2.4, 4.8, 7.2, 9.6, 12],
          "rgb": [0, 35, 170], "tol": 60, "min_width": 30, "exclude": [[0.45, 0.0, 0.85, 0.6]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bar_categories(image, at, CONFIG)
