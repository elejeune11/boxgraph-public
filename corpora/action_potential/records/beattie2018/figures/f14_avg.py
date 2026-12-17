"""Fig. F14 (page 41), Cell 3 panel: the thin black line (the same in every panel): the prediction of the model fitted to averaged data. The method is in _cellgrid.py beside this file; the
labels below are the printed tick labels (x from the inner ticks only; the frame edges are not labelled)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_cellgrid", Path(__file__).with_name("_cellgrid.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_cell(image, [float(a) for a in at], [-40, -20, 0, 20, 40], [0, 5, 10, 15, 20, 25], "black", x_edges=False, y_edges=True)
