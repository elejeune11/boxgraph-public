"""Fig. 9(a) (p. 22): the smooth curve (Eq. 34) for K_eq = 1.0: the fourth curve from the top at T = 2.5, the one through the plus signs. Picks are T: (rank from the top, lines crossing there). See _fig789.py for the method."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig789", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig789.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

PICKS = {1.7: (4, 4), 2.5: (4, 4), 3.5: (4, 4), 4.5: (4, 4)}


def read(image, at):
    return F.curve(image, at, '9a', PICKS)
