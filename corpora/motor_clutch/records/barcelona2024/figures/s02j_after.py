"""Supplementary Fig. 2j, diffusion coefficient of the DOPC bilayer after adding neutravidin (red squares, drawn
under the blue 'Before' series), at the three functionalisations 0 %, 1 % and 5 % (x = 1, 2, 3). Reading code in
_colourpoints.py; red error bar ends that lie within the blue error bar are hidden and not read."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_colourpoints", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_colourpoints.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

LABELS = ["0.6", "0.8", "1.0", "1.2", "1.4", "1.6", "1.8", "2.0"]


def read(image, at):
    return P.read_series(image, at, LABELS, "red", 3, over="blue")
