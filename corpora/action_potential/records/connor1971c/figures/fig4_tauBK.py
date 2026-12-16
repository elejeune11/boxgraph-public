"""Fig. 4 (p. 12): the line labelled tau_BK (the lower line). Followed from a seed on its flat left
part, and right of the y axis from a seed on its last segment, kept to x > 2 mV. See _fig45.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig45", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig45.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read4(image, at, [(333, 2150, -60, -2), (2533, 2393, 2, 31)])
