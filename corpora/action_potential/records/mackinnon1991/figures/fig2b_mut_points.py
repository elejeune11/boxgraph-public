"""Fig. 2b (p. 3): D431N single-channel currents (open squares) that stand clear of the
circles. See _f2b.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f2b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f2b.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_mut(image)
