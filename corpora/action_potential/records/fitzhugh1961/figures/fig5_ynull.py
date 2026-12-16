"""Fig. 5 (PDF p. 11): the broken straight y nullcline (labelled y-dot = 0), y against x.
Calibration in _plane.py. Seed: the only ink run between y = 0.1 and y = -0.2 in the column of
x = 0.65 (a dash of the falling straight line). The dashes are followed across their gaps (up to
150 px); values are asked only on dashes, away from the curves that cross the line."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_curve(image, at, 0.65, 0, 0.1, -0.2, max_gap=150)
