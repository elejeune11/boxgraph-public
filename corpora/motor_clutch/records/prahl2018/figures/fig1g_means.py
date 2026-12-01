"""Fig. 1G (PDF p. 4): mean tubulin mobile fraction (black line) with SEM bar of the three groups: DMSO, 100 nM PTX, 30 nM VBL

Read by `read_means` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, and the number of groups on the categorical axis.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
# the minor ticks (every 0.1) are found from 0 to 0.5 only, so the labels 0, 0.2, 0.4 are matched
# to every second tick from the low end
CONFIG = {'ylabels': [0, 0.2, 0.4], 'yevery': 2, 'n': 3, 'black': 60}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_means(image, at, CONFIG)
