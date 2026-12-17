"""Fig. 5D: the blue bold line (new model prediction) in the I-V panel (Pr3). The method is in _fig5d.py beside this file; the labels below are the
printed tick labels, frame edges first and last."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5d", Path(__file__).with_name("_fig5d.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, [-60,-40,-20,0,20,40,60], [0,0.2,0.4,0.6,0.8,1.0], "blue", x_edges=True, y_edges=True, y_scale="linear")
