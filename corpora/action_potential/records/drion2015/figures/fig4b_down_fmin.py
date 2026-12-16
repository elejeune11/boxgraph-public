"""Fig. 4B, Right: the minimum firing frequency of each curve (the lower end of the solid curve). The method is in _fig2a.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2a", Path(__file__).with_name("_fig2a.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_feature(image, at, feature="fmin", left_value=-10.0, right_value=80.0)
