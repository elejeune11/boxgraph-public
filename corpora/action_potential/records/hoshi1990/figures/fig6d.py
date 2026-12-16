"""Fig. 6D (p. 5): medians of mean interburst duration, boxes 1-3 (ShB, K18Q:K19Q, R14Q:R17Q).
y ticks 15 ... 40 ms (the axis starts at 15).
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ['15', '20', '25', '30', '35', '40'])
