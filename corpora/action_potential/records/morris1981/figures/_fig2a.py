"""Fig. 2a (PDF p. 5): measured voltage records of one fibre, all-K+ conditions, three stimuli
(480, 960 and 1200 uA/cm^2). Axes: V in mV, ticks every 10 mV right of the axis line (labels 30 ...
-30); time in ms, ticks every 25 ms on both sides of the axis (labels 0, 50, ..., 200). The x axis
is at V = -30 (labelled), the y axis at t = 0 (labelled). See _meas.py and _lib.py for the method. A
column is read only where it holds exactly three runs of curve ink (the traces separate after
~10 ms and join again at the end of the stimulus)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_meas.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

X_TICKS = (0.0, 25.0)
Y_TICKS = (-30.0, 10.0)
YSIDE = "right"
XSIDE = "both"


def read_trace(image, at, k):
    return _k.read_runs(image, at, X_TICKS, Y_TICKS, pick=k, n=3, yside=YSIDE, xside=XSIDE)


def read(image, at):
    return read_trace(image, at, 0)
