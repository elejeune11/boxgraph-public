"""Fig. F12 (page 39), Cell 2 panel: the thin black line (the same in every panel): the prediction of the model fitted to averaged data. The method is in _cellgrid.py beside this file; the
labels below are the printed tick labels (frame edges are the first and last x label)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_cellgrid", Path(__file__).with_name("_cellgrid.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_cell(image, [float(a) for a in at], [-120, -110, -100, -90, -80, -70, -60], [30, 100, 300, 1000, 3000], "black", x_edges=True, y_edges=True, y_scale="log10")
