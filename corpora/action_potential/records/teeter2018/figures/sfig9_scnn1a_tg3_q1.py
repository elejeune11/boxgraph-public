"""SI Fig. 9 (p. 26): the Scnn1a-Tg3 boxes (colour (0, 255, 255), as its label above the panel), bottom edge of the box (first quartile),
at GLIF levels 1-5; a box's level is the fifth of the plot width it lies in. See _boxes.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_boxes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_boxes.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, (0, 255, 255), "q1", (('20', '30', '40', '50', '60', '70', '80', '90'), '100', '10'), by_position=True)
