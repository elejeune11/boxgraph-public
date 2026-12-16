"""Fig. 7A, Middle: the FI curve of the reduced model (gA = 25 mS/cm2). The method is in _fig7a.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig7a", Path(__file__).with_name("_fig7a.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_curve(image, at, left_value=-3.0, right_value=5.0)
