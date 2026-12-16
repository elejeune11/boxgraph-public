"""Fig. 3a (p. 3): 9:1 mixture points (filled squares). See _f3a.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f3a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3a.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_mix_points(image)
