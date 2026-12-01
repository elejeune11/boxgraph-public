"""Fig. 8(b) (p. 21): the plus signs (numerical results of the full model for K_eq = 1.0) at T = 2, 3, 4, where they stand apart from the other symbols. Picks are (T, rank from the top, symbols found there). See _fig789.py for the method."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig789", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig789.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

def read(image, at):
    return F.symbols(image, '8b', [(2, 4, 4), (3, 3, 3), (4, 3, 3)])
