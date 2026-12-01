"""Fig. 5(c): A_b hat (bond density), filled triangles: every symbol of that shape found clear of the others (see _profile.py)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_profile", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_profile.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

XLAB = [(618, 10), (975, 20), (1330, 30), (1684, 40), (2040, 50), (2394, 60), (2751, 70), (3106, 80), (3462, 90)]
YLAB = [(528, 3), (1028, 2), (1525, 1), (2025, 0)]
EXCLUDE = []


def read(image, at):
    return P.read(image, XLAB, YLAB, 'triangle', exclude=EXCLUDE)
