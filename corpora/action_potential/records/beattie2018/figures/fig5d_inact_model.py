"""Fig. 5D: the blue bold line (new model prediction) in the inactivation tau panel (Pr4). The method is in _fig5d.py beside this file; the labels below are the
printed tick labels, frame edges first and last."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5d", Path(__file__).with_name("_fig5d.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, [-50,-40,-20,0,20,40,50], [0,5,10,15,20], "blue", x_edges=True, y_edges=True, y_scale="linear")
