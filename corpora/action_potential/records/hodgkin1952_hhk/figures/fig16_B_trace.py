"""Fig. 16 (p. 19), curve B: the continuous trace (traced from the experimental record), -40 mV step,
axon 25, 8 degC. Calibration and tracing in _fig16.py; times as fig16_A_trace."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_trace(image, at, "B")
