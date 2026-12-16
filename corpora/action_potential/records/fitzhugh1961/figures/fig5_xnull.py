"""Fig. 5 (PDF p. 11): the broken x nullcline (labelled x-dot = 0) near its left knee, y against x.
Calibration in _plane.py. Seed: the second ink run from the top between y = 1.2 and y = 0.5 in the
column of x = -0.9 (the first is the limit cycle C above it). The dashes are followed across
their gaps (up to 120 px). Values are asked only on dashes that no other line touches."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_curve(image, at, -0.9, 1, 1.2, 0.5, max_gap=120)
