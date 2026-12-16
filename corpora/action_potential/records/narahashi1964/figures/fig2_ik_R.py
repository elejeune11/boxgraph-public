"""Fig. 2 (p. 5): steady-state potassium current after washing, the open triangles with a
central dot (broken line). See _fig2.py for the calibration and the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.points(image, "triangle", "dotted", "IK after washing", pad=3.0)
