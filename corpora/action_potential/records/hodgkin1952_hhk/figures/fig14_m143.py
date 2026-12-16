"""Fig. 14 (p. 17): membrane current record for a depolarization of 143 mV (V = -143 mV), axon 41,
3.5 degC, inward current up. Shared reading in _fig14.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig14", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig14.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_record(image, at, 4)
