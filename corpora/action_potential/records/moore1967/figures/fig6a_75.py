"""Fig. 6 (p. 7), upper: K sea water, the 75 mV trace late: second of the three traces below -0.15 mA/cm2. See _fig6.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_level(image, at, "upper", -2.3, -0.15, 1, 3, "75 mV step (labelled at the right end)")
