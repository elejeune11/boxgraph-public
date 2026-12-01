"""Fig. 3G left (PDF p. 6): simulated traction force, blue curve (nmotor = 600, nclutch = 450, PTX)

Read by `read_line` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, the number of groups on a categorical axis, and the ink colour of the series.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0, 500, 1000, 1500], 'xlabels': [0.1, 1, 10, 100], 'xscale': 'log10', 'max_width': 60, 'tick_tol': 8, 'xmajor_len': 30, 'open': 11, 'seed_x': 0.15, 'rgb': [0, 48, 240], 'max_gap': 60}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_line(image, at, CONFIG)
