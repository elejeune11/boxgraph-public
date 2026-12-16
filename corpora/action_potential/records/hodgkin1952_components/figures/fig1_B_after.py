"""Fig. 1 B after the pulse: the tail of inward current after repolarization."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, "B", (158, 2840), (1841, 2795), "record B after the pulse")
