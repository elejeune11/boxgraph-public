"""Fig. 16 (p. 19), curve B: the dotted curve (the legend's equation, drawn below the baseline for the
-40 mV step). Dots read as in fig16_A_dots."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_dots(image, "B")
