"""Fig. 3B (p. 9): gbar_A A_A^4(V, oo) in umho, the steady-state activation of g_A: the line through
the open circles. The y axis is the frame's left side (at -60 mV); x ticks at -50, -40, -30, -20 mV
(labels printed at -40 and -20, -30 and -50 evenly between); y ticks left of the axis at
2 ... 12 umho. See _cs.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)


def read(image, at):
    cal = _cs.calibrate(image, [-50, -40, -30, -20], [2, 4, 6, 8, 10, 12], x_skip_yaxis=True)
    mask = _cs.line_mask(cal)
    return _cs.read_traced(cal, mask, at, seed=(1043, 1543))
