"""Supplementary Fig. 4a: hMSC cell area at 0.02 % RGD. Reading code in _dotplot.py (read_grid: groups placed on the grid of x-axis category ticks); the y tick labels are the printed ones, matched
to the tick marks found in the image; x is the group number, left to right."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_dotplot", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dotplot.py"))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def read(image, at):
    return D.read_grid(image, at, ["0", "1000", "2000", "3000", "4000", "5000"], 5, lum_max=60, hidden=(1, 5, 6, 10, 11, 15))
