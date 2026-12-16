"""Fig. 5 (p. 6): the 90 mV pair late (inward), where the control and TTX traces coincide: lower envelope between -0.9 and -0.05 mA/cm2. See _fig5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_band(image, at, "low", -0.9, -0.05, "90 mV pair (solid and dashed coincide)")
