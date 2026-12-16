"""SI Fig. 10 (p. 27): the Nkx2.1 boxes (colour (255, 105, 180), as its label above the panel), bottom edge of the box (first quartile),
at GLIF levels 1-5; a box's level is the fifth of the plot width it lies in. See _boxes.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_boxes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_boxes.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, (255, 105, 180), "q1", (('0', '20', '40', '60', '80'), '100', '-20'), by_position=True)
