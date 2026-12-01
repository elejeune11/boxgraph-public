"""Fig. 5(b): A_b hat (bond density), filled triangles: every symbol of that shape found clear of the others (see _profile.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_profile", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_profile.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

XLAB = [(614, 10), (966, 20), (1319, 30), (1672, 40), (2026, 50), (2381, 60), (2733, 70), (3087, 80), (3440, 90)]
YLAB = [(530, 3), (1026, 2), (1530, 1)]
EXCLUDE = []


def read(image, at):
    return P.read(image, XLAB, YLAB, 'triangle', exclude=EXCLUDE)
