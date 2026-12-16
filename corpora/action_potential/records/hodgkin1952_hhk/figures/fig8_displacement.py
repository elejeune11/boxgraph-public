"""Fig. 8 (p. 10): initial displacement after a short shock against the shock charge, axon 18,
23 degC. Scale bars labelled 110 mV. Shared reading in _fig8_9.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8_9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8_9.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, mv=110.0)
