"""Fig. 11 (PDF p. 18): the single pacemaker trace. Axes: V in mV, ticks every 10 mV (labels 50, 0,
-50; the x axis is at -50); time in ms, ticks every 100 ms (labels 0, 200, ..., 800; the y axis is
at 0). The one line is followed from its start near -50 mV (_lib.track). See _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_tracked(image, at, (0.0, 100.0), (-50.0, 10.0), start_value=-50.0, yside="both", xside="both",
                           solid_w=0.06)
