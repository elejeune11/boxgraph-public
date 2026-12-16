"""Fig. 2b (PDF p. 5): the all-K+ model, three traces labelled 400, 100 and 25 (top to bottom).
Axes: V in mV, ticks every 5 mV right of the axis (labels 20 ... -50 every 10); time in ms, ticks
every 20 ms above the axis (labels 0, 40, ..., 200). See _lib.py for the method. A column is read
only where it holds exactly three runs of curve ink (the traces separate after the first ms)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

# the y axis is at t = 0 (labelled 0), ticks every 20 ms (labels every 40 ms)
X_TICKS = (0.0, 20.0)
# the x axis is at V = -50 (labelled -50), ticks every 5 mV (labels every 10 mV); the low ticks are
# hidden by the traces rising beside the axis
Y_TICKS = (-50.0, 5.0)


def read_trace(image, at, k):
    return _k.read_runs(image, at, X_TICKS, Y_TICKS, pick=k, n=3, yside="right", xside="above")
