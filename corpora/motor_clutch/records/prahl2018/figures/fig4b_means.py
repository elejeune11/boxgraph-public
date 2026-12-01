"""Fig. 4B (PDF p. 8): mean strain energy (black line) with SEM bar of the seven groups on 9.3 kPa gels: DMSO, CAL, BBS, VBL, VBL+BBS, PTX, PTX+BBS

Read by `read_means` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, the number of groups on a categorical axis, and the ink colour of the series.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [0.0001, 0.001, 0.01, 0.1, 1, 10, 100], 'yscale': 'log10', 'n': 7, 'black': 45}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_means(image, at, CONFIG)
