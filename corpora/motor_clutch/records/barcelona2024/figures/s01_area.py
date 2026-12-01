"""Supplementary Fig. 1, hMSC cell area: the nine groups (DOPC, DPPC, Glass x 0.02, 0.2, 2 % RGD), mean line and SD
bar of each. Reading code in _dotplot.py; the y tick labels are the printed ones, matched to the tick marks found
in the image."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_dotplot", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dotplot.py"))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def read(image, at):
    return D.read_groups(image, at, ["0", "1000", "2000", "3000", "4000"], 9)
