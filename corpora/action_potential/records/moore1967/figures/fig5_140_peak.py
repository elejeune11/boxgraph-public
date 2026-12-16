"""Fig. 5 (p. 6): the 140 mV trace in K sea water before TTX (solid), early outward transient: upper envelope above 2.5 mA/cm2. See _fig5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_band(image, at, "high", 2.5, 5.2, "uppermost trace: 140 mV step, K sea water before TTX")
