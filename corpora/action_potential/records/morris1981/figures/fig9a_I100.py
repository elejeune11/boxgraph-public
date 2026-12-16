"""Fig. 9a (PDF p. 16): the solid trace labelled 100 (the lowest once the traces separate) of the
V,N-reduced system. Axes: V in mV, ticks every 10 mV (labels 50, 0, -50; the x axis is at -50);
time in ms, ticks every 20 ms (labels 0, 40, ..., 200; the y axis is at 0). The other traces are
dashed (small components, left out) or lie above it; the lowest run of solid ink in a column is
read. See _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_runs(image, at, (0.0, 20.0), (-50.0, 10.0), pick=-1, n=None, yside="both", xside="both",
                        solid_w=0.06)  # the thin solid lines break into pieces; dashes are shorter
