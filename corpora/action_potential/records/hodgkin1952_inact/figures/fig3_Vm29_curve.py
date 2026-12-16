"""Fig. 3 (p. 4): the smooth curve of the V1 = -29 mV time course, at durations clear of circles,
arrows, labels and ticks. Calibration and curve tracing are in _fig3.py; the interval is 2 px plus a
sixth of the run length plus the y-scale misfit plus the local slope times the x-scale misfit."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, "Vm29")
