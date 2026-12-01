"""Fig. 4C (PDF p. 8): simulated traction force at ksub = 10 pN/nm, seven outlined bars: DMSO, CAL, BBS, VBL, VBL+BBS, PTX, PTX+BBS

Read by `read_bar_tops` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, the number of groups on a categorical axis, and the ink colour of the series.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0, 200, 400, 600, 800, 1000, 1200, 1400], 'min_width': 60, 'tick_tol': 8}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bar_tops(image, at, CONFIG)
