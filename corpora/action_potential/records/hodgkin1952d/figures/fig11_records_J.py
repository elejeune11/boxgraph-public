"""Fig. 11, right-hand column, record J: the observed membrane current, on the record's own zero stroke. See _fig11.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, "J")
