"""Fig. 4B (p. 4), panel C -> O: medians of the opening rate delta, boxes 1-6 left to right
(ShB, D14-40, D6-60, D6-57, D6-46, D6-9). y ticks 2000 ... 5000 1/s.
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ['2000', '2500', '3000', '3500', '4000', '4500', '5000'])
