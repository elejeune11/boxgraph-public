"""Fig. 6 (p. 7), lower: Rb sea water + 150 nM TTX, the -35 mV trace: the only trace above 0.1 mA/cm2 after 20 ms (upper envelope). See _fig6.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_env(image, at, "lower", 0.1, 0.6, "high", "-35 mV, Rb sea water with TTX")
