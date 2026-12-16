"""Fig. 6 (p. 7), centre: K sea water + 100 nM TTX, the 85 mV trace late: second of three traces below -0.15 mA/cm2. See _fig6.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_level(image, at, "centre", -2.2, -0.15, 1, 3, "85 mV step with TTX (labelled at the right end)")
