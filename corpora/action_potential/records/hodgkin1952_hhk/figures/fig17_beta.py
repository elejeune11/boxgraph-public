"""Fig. 17 (p. 23), record beta: potential difference between the current measuring electrodes
(v_d - v_c), compensated feed-back, axon 34, 4 degC. Shared reading in _fig17.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig17", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig17.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_trace(image, at, row=1, col=1)
