"""Fig. 3d (PDF p. 6): the computed poststimulus response of the model with Ca++ accumulation (Eq. 8),
one curve. Axes: V in mV, ticks every 5 mV right of the axis line (labels 25, 15, ..., -35); time in
s, ticks every 0.5 s above the axis (labels 0 ... 5). The x axis is at V = -35, the y axis at t = 0
(both labelled). See _meas.py and _lib.py for the method; a column is read where it holds exactly
one run of curve ink (not on the near-vertical fall at ~3.7 s)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_meas.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

X_TICKS = (0.0, 0.5)
Y_TICKS = (-35.0, 5.0)
YSIDE = "right"
XSIDE = "above"


def read(image, at):
    return _k.read_runs(image, at, X_TICKS, Y_TICKS, pick=0, n=1, yside=YSIDE, xside=XSIDE)
