"""Fig. 5: the open markers (n_oo of axons 15, 17, 18, 20, 21), every one the marker finder
separates. See _fig5.py, _g.py, _hh.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.points(image, F.SPEC)
