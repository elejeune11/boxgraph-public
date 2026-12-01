"""Fig. 5(a): A_b hat (bond density), filled triangles: every symbol of that shape found clear of the others (see _profile.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_profile", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_profile.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

XLAB = [(589, 10), (942, 20), (1296, 30), (1650, 40), (2004, 50), (2356, 60), (2710, 70), (3062, 80), (3415, 90)]
YLAB = [(544, 3), (1046, 2), (1541, 1), (2048, 0)]
EXCLUDE = []


def read(image, at):
    return P.read(image, XLAB, YLAB, 'triangle', exclude=EXCLUDE)
