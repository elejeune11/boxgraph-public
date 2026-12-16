"""Fig. 15 (p. 18), 22 degC column (axon 18), record labelled -100 mV. Shared reading in _fig15.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig15", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig15.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_record(image, at, 1, 2)
