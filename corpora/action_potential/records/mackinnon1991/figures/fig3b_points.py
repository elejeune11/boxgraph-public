"""Fig. 3b (p. 3): the Eq. 5 left-hand side from the Fig. 3a data (filled squares) with error
bars. See _f3b.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f3b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3b.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_points(image)
