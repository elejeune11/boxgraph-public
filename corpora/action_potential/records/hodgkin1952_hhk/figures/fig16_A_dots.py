"""Fig. 16 (p. 19), curve A: the dotted curve the legend says was calculated from
I* = 6.8[exp(-0.159t) - exp(-t)]. Every isolated dot (area 150-600 px at 900 dpi, round) in panel A is
read at its own time; dots that touch the solid trace merge with it and are not read. Calibration in
_fig16.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_dots(image, "A")
