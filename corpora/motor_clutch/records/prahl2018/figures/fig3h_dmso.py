"""Fig. 3H right (PDF p. 6): simulated F-actin flow, black curve (nmotor = 1000, nclutch = 750, DMSO); the left panel's black curve lies partly under the blue one

Read by `read_line` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, the number of groups on a categorical axis, and the ink colour of the series.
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
