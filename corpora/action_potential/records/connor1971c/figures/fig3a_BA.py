"""Fig. 3A (p. 9): B_A(V, oo), the normalized steady-state inactivation of g_A: the line through the
open circles. The y axis is the frame's left side (at -100 mV, not labelled); x ticks at -90 ...
-40 mV every 10 mV (labels printed at -80, -60, -40, the others evenly between); y ticks left of
the axis at 0.2 ... 1.0. The line ends on the x axis near -38 mV, where it cannot be told from the
axis. See _cs.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)


def read(image, at):
    cal = _cs.calibrate(image, [-90, -80, -70, -60, -50, -40], [0.2, 0.4, 0.6, 0.8, 1.0], x_skip_yaxis=True)
    mask = _cs.line_mask(cal)
    return _cs.read_traced(cal, mask, at, seed=[(1107, 963), (1973, 2094)])
