"""Fig. 11 (p. 14), record A: membrane current after a 65 mV hyperpolarization (V = +65 mV), axon 41,
3.8 degC, inward current upward. Calibration and tracing in _fig11.py; zero is midway between the
+1 and -1 mA/cm2 dotted lines."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_trace(image, at, "A")
