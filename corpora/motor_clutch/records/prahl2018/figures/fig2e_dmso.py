"""Fig. 2E (PDF p. 5): measured spread area, DMSO (open black circles, black SEM bars; reproduced from Fig. 2B)

Read by `read_open_circles` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, and the ink colour of the series.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0, 500, 1000, 1500, 2000, 2500], 'xlabels': [0.1, 1, 10, 100, 1000], 'xscale': 'log10', 'max_width': 60, 'tick_tol': 8, 'xmajor_len': 30, 'xcorners': True}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_open_circles(image, at, CONFIG)
