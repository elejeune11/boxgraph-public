"""Fig. 3 B (p. 6): the circles filled in their lower half (25 mM K), each at its centre; not the nested circles at -140, -120 and -30 mV."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("3b_K25", image, at)
