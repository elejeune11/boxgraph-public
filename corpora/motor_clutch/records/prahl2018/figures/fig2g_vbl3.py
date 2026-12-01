"""Fig. 2G (PDF p. 5): measured random motility coefficient, 3 nM VBL (orange diamonds, orange SEM bars)

Read by `read_coloured_points` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, the number of groups on a categorical axis, and the ink colour of the series.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0, 1, 2, 3, 4], 'xlabels': [0.1, 1, 10, 100, 1000], 'xscale': 'log10', 'max_width': 60, 'tick_tol': 8, 'xmajor_len': 30, 'xcorners': True, 'rgb': [240, 144, 64], 'open': 15, 'min_area': 200, 'xtol': 25}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_coloured_points(image, at, CONFIG)
