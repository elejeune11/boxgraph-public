"""SI Fig. 8 (p. 25): the blue boxes (excitatory neurons), bottom edge of the box (first quartile), at GLIF levels 1-5. See _boxes.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_boxes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_boxes.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "blue", "q1")
