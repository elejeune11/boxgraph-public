"""Fig. 5C (PDF p. 9): simulated F-actin flow, the black curve (nx-link = 0, the reference condition)

Read by `read_line` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, and the ink colour of the series (black; the opening removes the thinner black arrow).
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0, 20, 40, 60, 80, 100], 'xlabels': [0.1, 1, 10, 100], 'xscale': 'log10', 'max_width': 60, 'tick_tol': 8, 'xmajor_len': 30, 'open': 11, 'seed_x': 0.15}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_line(image, at, CONFIG)
