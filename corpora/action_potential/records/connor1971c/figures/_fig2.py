"""Fig. 2 (p. 8): B_I(V, oo) (open circles) and A_I^3(V, oo) (filled circles) of the inward
conductance, each a straight-line interpolation between its markers.

Calibration: the y axis is the frame's left side (at -50 mV, which is not labelled); x ticks below
the axis at -40, -30, -20, -10, 0, +10, +20 mV (labels printed at -40, -20, 0, +20, the others
evenly between); y ticks left of the axis every tenth from 0.1 to 1 (labels printed at 0.5 and 1,
the others evenly between). The two lines cross near -22 mV; there the run is marked ambiguous.
See _cs.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)

YL = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]


def read_line(image, at, seed):
    cal = _cs.calibrate(image, [-40, -30, -20, -10, 0, 10, 20], YL, x_skip_yaxis=True, x_side="both")
    mask = _cs.line_mask(cal)
    return _cs.read_traced(cal, mask, at, seed=seed)
