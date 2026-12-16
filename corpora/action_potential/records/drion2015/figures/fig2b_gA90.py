"""Fig. 2B, Left: the gA = 90 (light blue) IV curve of the main panel. The method is in _fig2b.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2b", Path(__file__).with_name("_fig2b.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_curve(image, at, colour=(96, 190, 237))
