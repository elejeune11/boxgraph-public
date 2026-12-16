"""Fig. 6, Right, Bottom (ventral cochlear nucleus neuron): the orange FI curve. The method is in _fig6fi.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig6fi", Path(__file__).with_name("_fig6fi.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_curve(image, at, colour="orange", left_value=15.0, right_value=45.0, top_value=70.0)
