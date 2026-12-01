"""Supplementary Fig. 7a: hMSC P-RUNX2/RUNX2 ratio by In-Cell Western (7 days). Reading code in _dotplot.py (read_groups: mean lines found left to right); the y tick labels are the printed ones, matched
to the tick marks found in the image; x is the group number, left to right."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_dotplot", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dotplot.py"))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def read(image, at):
    return D.read_groups(image, at, ["-0.5", "0.0", "0.5", "1.0", "1.5", "2.0", "2.5"], 9)
