"""Fig. 5 (PDF p. 11): the upper branch of the stable limit cycle C (the outermost curve at the top,
the one the label "Stable limit cycle C" points to), y against x. Calibration in _plane.py.
Seed: the topmost ink run between y = 1.2 and y = 0.5 in the column of x = 1 (above it are only
the parameter labels, further left). Followed both ways; where the y nullcline or an arrowhead
crosses it no value is asked."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_curve(image, at, 1.0, 0, 1.2, 0.5)
