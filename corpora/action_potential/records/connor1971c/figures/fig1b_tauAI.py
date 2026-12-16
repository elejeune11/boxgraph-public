"""Fig. 1B (p. 6): tau_AI, the activation time constant of g_I, against membrane potential: the
straight-line interpolation between the open circles used in the computations.
x ticks below the axis at -40 ... +30 mV (at 0 mV the y axis continues below the x axis); y ticks
cross the axis at 2 ... 10 msec. See _cs.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)


def read(image, at):
    cal = _cs.calibrate(image, [-40, -30, -20, -10, 0, 10, 20, 30], [2, 4, 6, 8, 10])
    mask = _cs.line_mask(cal)
    return _cs.read_traced(cal, mask, at, seed=(333, 123))
