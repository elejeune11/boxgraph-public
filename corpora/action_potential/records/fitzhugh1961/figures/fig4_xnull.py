"""Fig. 4 (PDF p. 10): the broken N-shaped x nullcline labelled x-dot = 0 (z = 0), middle branch,
y against x. Calibration in _plane.py. Seed: the only ink run between y = 0.6 and y = 0.3 in the
column of x = -0.5 (on a dash of the middle branch). Dashes are followed across their gaps (up
to 150 px); values are asked only on dashes that no other line touches."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_curve(image, at, -0.5, 0, 0.6, 0.3, max_gap=150)
