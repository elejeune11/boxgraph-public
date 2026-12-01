"""Supplementary Fig. 2j, diffusion coefficient of the DOPC bilayer before adding neutravidin (blue circles), at the
three functionalisations 0 %, 1 % and 5 % (x = 1, 2, 3 as printed under the axis). Reading code in _colourpoints.py;
the y tick labels are the printed ones (0.6 to 2.0), matched to the tick marks found in the image."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_colourpoints", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_colourpoints.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

LABELS = ["0.6", "0.8", "1.0", "1.2", "1.4", "1.6", "1.8", "2.0"]


def read(image, at):
    return P.read_series(image, at, LABELS, "blue", 3)
