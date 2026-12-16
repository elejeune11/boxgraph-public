"""Fig. 3 (p. 4): the open circles of the V1 = -29 mV time course. Calibration, circle finding and
the assignment of circles to curves are in _fig3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_points(image, "Vm29")
