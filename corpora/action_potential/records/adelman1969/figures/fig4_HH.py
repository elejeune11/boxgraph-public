"""Fig. 4 (p. 7): the finely dashed curve labelled H & H, where it is clear of circles and other curves."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("4_HH", image, at)
