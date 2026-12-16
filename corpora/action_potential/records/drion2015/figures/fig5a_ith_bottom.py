"""Fig. 5A, Top Left: the bottom row of cells of the current threshold map. The method is in _fig5a.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5a", Path(__file__).with_name("_fig5a.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_row(image, at, row="bottom", v_left=-17.0, v_right=17.0)
