"""SI Fig. 16d (p. 34, affinity propagation): the horizontal position (median subthreshold voltage difference measure) of each black dot, GLIF1-GLIF4 in the order of the polyline. See _sfig16.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_sfig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sfig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "red", "x", ['0.08', '0.10', '0.12', '0.14', '0.16', '0.18', '0.20', '0.22', '0.24'], ['0.07', '0.08', '0.09', '0.10', '0.11', '0.12', '0.13', '0.14', '0.15'], ['0.6', '0.7', '0.8', '0.9', '1.0', '1.1', '1.2'])
