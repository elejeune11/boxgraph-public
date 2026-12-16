"""Fig. 16 (p. 19), curve A: the continuous trace (traced from the experimental record), +40 mV step,
axon 25, 8 degC. Calibration and tracing in _fig16.py. Read on the falling phase, from 4 usec (past the
peak, where the trace is a single line) to 75 usec (before the right frame)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig16.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_trace(image, at, "A")
