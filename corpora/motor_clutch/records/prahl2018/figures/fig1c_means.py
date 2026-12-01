"""Fig. 1C (PDF p. 4): mean EB1-eGFP comet velocity (black line) with SEM bar of the five groups: DMSO, 1 nM PTX, 100 nM PTX, 3 nM VBL, 30 nM VBL

Read by `read_means` in the shared code _kit.py (method and intervals in its docstrings). CONFIG holds only
what the code cannot find by itself: the printed tick labels, matched in order to the tick marks
found, and the number of groups on the categorical axis.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {'ylabels': [-200, 0, 200, 400, 600], 'n': 5, 'black': 60}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_means(image, at, CONFIG)
