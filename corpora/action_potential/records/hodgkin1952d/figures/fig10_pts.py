"""Fig. 10: the open markers, h_oo of axons 38, 39 and 39*, every one the marker finder separates.
See _fig10.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.points(image, F.SPEC)
