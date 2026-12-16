"""Fig. 1A (p. 6): tau_BI, the inactivation time constant of g_I, against membrane potential: the
straight-line interpolation between the data points (open circles) used in the computations.
x ticks -40 ... +30 mV; y ticks on the axis at 0 mV, 20 ... 80 msec. See _cs.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)


def read(image, at):
    cal = _cs.calibrate(image, [-40, -30, -20, -10, 0, 10, 20, 30], [20, 40, 60, 80])
    mask = _cs.line_mask(cal)
    return _cs.read_traced(cal, mask, at, seed=(330, 127))
