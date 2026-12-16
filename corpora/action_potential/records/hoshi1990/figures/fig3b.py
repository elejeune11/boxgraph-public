"""Fig. 3B (p. 3): medians of mean open duration, boxes 1-5 left to right (D23-37, D25-33,
D28-34, ShB, 2x31-71). y ticks 0.0 ... 2.0 ms.
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ['0.0', '0.5', '1.0', '1.5', '2.0'])
