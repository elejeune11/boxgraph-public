"""Fig. 6: A_b hat (bond density), filled triangles: every symbol of that shape found clear of the others (see _profile.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_profile", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_profile.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

XLAB = [(612, 10), (964, 20), (1314, 30), (1665, 40), (2018, 50), (2370, 60), (2724, 70), (3078, 80), (3428, 90)]
YLAB = [(575, 3), (1079, 2), (1577, 1), (2094, 0)]
EXCLUDE = [(1080, 50, 1960, 1360)]


def read(image, at):
    return P.read(image, XLAB, YLAB, 'triangle', exclude=EXCLUDE)
