"""Text-fig. 3a, curve 1 (open circles with a central dot): log10(current/rheobase) against the
interval from make of current to the first impulse, class 1 axon. Calibration and marker finding
in _fig3.py; the legend's two sample circles are left out by position. No error bars are drawn."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

PANEL = dict(ycol_range=(0.03, 0.12), xrow_range=(0.85, 0.95), right_col_range=(0.95, 1.0),
             exclude=[(0.40, 0.10, 0.72, 0.25)])  # the legend


def read(image, at):
    P = _m.Panel(image, **PANEL)
    return P.read_markers(P.open_circles(), "open circle (curve 1)")
