"""Fig. 8(a) (p. 21): the smooth curve (Eq. 34) for K_eq = 0.001: the first curve from the top at T = 2.5, the one through the squares. Picks are T: (rank from the top, lines crossing there). See _fig789.py for the method."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig789", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig789.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

PICKS = {1.7: (1, 4), 2.5: (1, 4), 3.5: (1, 4), 4.5: (1, 4)}


def read(image, at):
    return F.curve(image, at, '8a', PICKS)
