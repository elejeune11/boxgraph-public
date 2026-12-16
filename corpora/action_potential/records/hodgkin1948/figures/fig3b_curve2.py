"""Text-fig. 3b, curve 2 (filled dots): log10(current/rheobase) against the interval between the
1st and 2nd impulses, a second class 1 axon. Calibration and marker finding in _fig3.py; panel a
(the inset) and b's legend are left out by position. Where a dot touches an open circle of curve 1
the circle's ring is removed first, so the dot is read on its own. No error bars are drawn."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

PANEL = dict(ycol_range=(0.03, 0.12), xrow_range=(0.88, 0.98), right_col_range=(0.93, 0.99),
             right_rows=(0.57, 1.0),  # b's right frame below the inset
             top_label=1.2,           # the label printed at the frame's top corner, off the tick spacing
             exclude=[(0.20, 0.0, 1.0, 0.57),    # the inset, panel a
                      (0.48, 0.60, 0.74, 0.69)])  # b's legend


def read(image, at):
    P = _m.Panel(image, **PANEL)
    return P.read_markers(P.filled_dots(), "filled dot (curve 2)")
