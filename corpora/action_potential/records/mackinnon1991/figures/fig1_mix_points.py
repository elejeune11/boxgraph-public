"""Fig. 1 (p. 2): 1:1 mixture points (open squares) with their error bars. See _f1.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_open(image, "square")
