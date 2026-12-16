"""Fig. 4b (p. 7): the open triangles (-I_Na, uA/cm^2, left log ordinate) against time in the pulse to
0 mV (the abscissa, labelled pulse duration). Calibration and marker finding in _fig4b.py.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4b.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    cal, sq, tr = _f.markers(image)
    return _f.points(cal, "left", tr, "open triangle (-I_Na, left log ordinate)", 8.0)
