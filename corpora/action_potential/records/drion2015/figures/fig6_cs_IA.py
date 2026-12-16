"""Fig. 6, Middle, Top (crab motor axon, Connor-Stevens model): the upper bar (IA, drawn x200). The method is in _fig6bar.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig6bar", Path(__file__).with_name("_fig6bar.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_bar(image, at, which="upper", half_range=6, factor=200)
