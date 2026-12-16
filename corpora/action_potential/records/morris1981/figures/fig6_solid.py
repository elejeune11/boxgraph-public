"""Fig. 6 (PDF p. 13): the solid line (the caption assigns it gCa = 4, gK = 8) of the full V, M, N
system. Axes: V in mV, ticks every 5 mV (labels 20 ... -50 every 10; the x axis is at -50); time in
ms, ticks every 20 ms (labels 0, 40, ..., 200; the y axis is at 0). The broken line is drawn with
+ markers, many of which touch the solid line; the solid line is followed from its start at
-50 mV by continuity (_lib.track), and a column is not read where a marker touches it. See _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read(image, at):
    return _k.read_tracked(image, at, (0.0, 20.0), (-50.0, 5.0), start_value=-50.0, yside="right", xside="above")
