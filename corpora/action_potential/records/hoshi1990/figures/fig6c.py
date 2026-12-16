"""Fig. 6C (p. 5): medians of mean burst duration, boxes 1-3 (ShB, K18Q:K19Q, R14Q:R17Q). y ticks
0.0 ... 8.0 ms.
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ['0.0', '2.0', '4.0', '6.0', '8.0'])
