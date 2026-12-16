"""Fig. 3 (PDF p. 9): the broken straight y nullcline (labelled y-dot = 0), y against x.
Calibration in _plane.py. Seed: the only ink run between y = 0.6 and y = 0.2 in the column of
x = 0.4. Dashes are followed across their gaps (up to 150 px); values are asked only on dashes."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_curve(image, at, 0.4, 0, 0.6, 0.2, max_gap=150)
