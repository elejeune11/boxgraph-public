"""Fig. 3b (PDF p. 6): the all-Ca++ model with the nonlinear driving force, three traces labelled
50, 25 and 15 (top to bottom once they separate). Axes: V in mV with ticks every 5 mV crossing the
axis (labels 35, 0, -35; the x axis is at -35); time in ms with ticks every 20 ms crossing the axis
(labels 0, 40, ..., 200; the y axis is at 0). See _lib.py for the method. A column is read only where
it holds exactly three runs of curve ink."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read_trace(image, at, k):
    return _k.read_runs(image, at, (0.0, 20.0), (-35.0, 5.0), pick=k, n=3, yside="both", xside="both")
