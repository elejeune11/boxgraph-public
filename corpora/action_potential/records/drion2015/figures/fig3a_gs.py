"""Fig. 3A, Right, lower panel: the blue slow-DIC curve gs(V). The method is in _fig3a.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig3a", Path(__file__).with_name("_fig3a.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_curve(image, at, panel="gs", colour=(0, 48, 255))
