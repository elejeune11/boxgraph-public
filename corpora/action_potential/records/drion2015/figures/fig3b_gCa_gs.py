"""Fig. 3B, Right Bottom: the abscissa gs(Vth) of each coloured point. The method is in _fig3b_right.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig3b_right", Path(__file__).with_name("_fig3b_right.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_feature(image, at, feature="gs")
