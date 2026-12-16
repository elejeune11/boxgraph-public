"""Fig. 10 (PDF p. 17), one panel per crop: the solid "control" solution (Fig. 9 for I = 300) and the
dashed solution after one parameter change. Axes: V in mV, ticks every 10 mV crossing the axis
(labels 50, 0, -50 on the left panels; the x axis is at -50); time in ms, ticks every 20 ms crossing
the axis (labels 0, 40, ..., 200 on the lower panels; the y axis is at 0). The solid line is followed
from its start at -50 mV by continuity (_lib.track); the dashed line is what remains once the
followed solid line is erased, read where a column holds exactly one run of it (_lib.read_other),
within -24 to 60 mV so that the panel's text (near -30 mV) is left out. See _lib.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def read_solid(image, at):
    return _k.read_tracked(image, at, (0.0, 20.0), (-50.0, 10.0), start_value=-50.0, yside="both", xside="both",
                           solid_w=0.06)


def read_dashed(image, at):
    return _k.read_other(image, at, (0.0, 20.0), (-50.0, 10.0), start_value=-50.0, vrange=(-24.0, 60.0),
                         yside="both", xside="both", solid_w=0.06)
