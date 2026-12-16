"""SI Fig. 12, bottom left (p. 29, affinity propagation): the pink line (adjusted Rand index of random feature sets, right axis), at each category (GLIF1, GLIF2, GLIF3, GLIF4, Features no spike-shape, Features). See _ari.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ari", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ari.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "pink", "right", ['0.0', '0.2', '0.4', '0.6', '0.8', '1.0', '1.2'], ['0', '0.05', '0.1', '0.15'], 6)
