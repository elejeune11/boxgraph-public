"""Fig. 3 (p. 4), lower: Cs sea water + 150 nM TTX, the +110 mV trace (1st from the top). See _fig3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_trace(image, at, 110, "+110 mV, Cs sea water with TTX")
