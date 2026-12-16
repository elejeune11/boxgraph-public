"""SI Fig. 6 (p. 22): the blue boxes (excitatory neurons), bottom edge of the box (first quartile), at GLIF levels 1-5, with the
measured (not post-hoc optimized) threshold. The y axis is printed 0.0 to 1.0 (a fraction,
although its title says %). See _boxes.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_boxes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_boxes.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "blue", "q1", (("0.2", "0.4", "0.6", "0.8"), "1.0", "0.0"))
