"""Fig. 4D: the minimum frequency of the points for the steps-down protocol. The method is in _fig4d.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig4d", Path(__file__).with_name("_fig4d.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_points(image, at, protocol="down")
