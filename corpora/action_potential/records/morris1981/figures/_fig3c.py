"""Fig. 3c (PDF p. 6): measured voltage records of one fibre, two stimuli of 360 uA, 100 ms long, 1 min
apart; the caption says "upper trace first". Axes: V in mV, ticks every 5 mV right of the axis line
(labels every 10 mV, 30 ... -30); time in s, ticks every 1 s on both sides of the axis (labels 0,
2, ..., 20). The x axis is at V = -30, the y axis at t = 0 (both labelled). See _meas.py and
_lib.py for the method. A column is read only where it holds exactly two runs of curve ink: the
upper run is the first (longer) plateau, the lower the second; after the second falls back
(~13.5 s) it is still the lower run."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_meas.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

X_TICKS = (0.0, 1.0)
Y_TICKS = (-30.0, 5.0)
YSIDE = "right"
XSIDE = "both"


def read_trace(image, at, k):
    return _k.read_runs(image, at, X_TICKS, Y_TICKS, pick=k, n=2, yside=YSIDE, xside=XSIDE)
