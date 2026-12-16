"""SI Fig. 16a (p. 34, binary splitting): the horizontal position (median % explained variance) of each black dot, GLIF1-GLIF4 in the order of the polyline. See _sfig16.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_sfig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sfig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "black", "x", ['67', '68', '69', '70', '71', '72', '73', '74', '75'], ['0.06', '0.08', '0.10', '0.12', '0.14', '0.16', '0.18'], ['0.7', '0.8', '0.9', '1.0', '1.1', '1.2', '1.3', '1.4'])
