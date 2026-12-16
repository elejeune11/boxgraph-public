"""Fig. 6, Middle, Lower Middle (dorsal cochlear nucleus neuron): the upper bar (IA,1, drawn x10^3). The method is in _fig6bar.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig6bar", Path(__file__).with_name("_fig6bar.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_bar(image, at, which="upper", half_range=0.05, factor=1000)
