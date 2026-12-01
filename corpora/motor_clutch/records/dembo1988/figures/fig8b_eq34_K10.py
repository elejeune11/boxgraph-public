"""Fig. 8(b) (p. 21): the smooth curve (Eq. 34) for K_eq = 10: the third curve from the top at T = 2.5, the one through the crosses. Picks are T: (rank from the top, lines crossing there). See _fig789.py for the method."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig789", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig789.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

PICKS = {1.7: (3, 4), 2.5: (3, 4), 3.5: (3, 4), 4.5: (2, 3)}


def read(image, at):
    return F.curve(image, at, '8b', PICKS)
