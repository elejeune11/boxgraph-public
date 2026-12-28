"""Fig. 7 (p. 11): the open triangles (50 mM K), each at its centroid; not the symbols that merge at -40 mV nor the triangle at -50 mV, hidden on the axis."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("7_K50", image, at)
