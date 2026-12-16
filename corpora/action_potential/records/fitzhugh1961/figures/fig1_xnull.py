"""Fig. 1 (PDF p. 4): the broken N-shaped x nullcline (labelled x-dot = 0, z = 0) around its left
knee, on its dashes; y against x. Calibration in _plane.py (BVP labels). Seed: the top ink run
between y = 0.75 and y = 0.6 in the column of x = -0.95 (a dash just right of the knee's top; the
trajectories pass above it at y > 0.75 and to its right). Gaps up to 120 px are bridged."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_curve(image, at, -0.95, 0, 0.75, 0.6, max_gap=120)
