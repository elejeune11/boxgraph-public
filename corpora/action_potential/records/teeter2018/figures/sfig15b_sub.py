"""SI Fig. 15b (p. 33): the five dots, GLIF1-GLIF5 along the polyline (GLIF1 at its upper end,
GLIF5 at its lower right end, as labelled); value: the median subthreshold voltage difference
measure (y axis, labels 0.08-0.24). See _sfig16.py for the method (one colour, black)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_sfig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sfig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

XL = ["66", "68", "70", "72", "74", "76", "78"]
YL = ["0.08", "0.10", "0.12", "0.14", "0.16", "0.18", "0.20", "0.22", "0.24"]


def read(image, at):
    return _f.read(image, at, "black", "y", XL, YL, YL, start_low=False, single=True)
