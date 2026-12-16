"""Fig. 3B, Left Bottom: the slow-DIC curve gs(V) for gCa = 0.4 mS/cm2, drawn in colour (215, 78, 161). The method is in _fig3b.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig3b", Path(__file__).with_name("_fig3b.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_curve(image, at, colour=(215, 78, 161), tol=25)
