"""Fig. 5 (p. 6): the 140 mV trace with 100 nM TTX (dashed), late: upper envelope between 1.6 and 2.3 mA/cm2. See _fig5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_band(image, at, "high", 1.6, 2.3, "upper of the 140 mV pair late: the dashed TTX trace")
