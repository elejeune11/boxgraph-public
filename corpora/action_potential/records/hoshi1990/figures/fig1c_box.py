"""Fig. 1C (p. 2), right: box plots of mean open durations, ShB (lower box, position 1) and ShB
after trypsin (upper box, position 2), drawn in one column. y ticks 0.0 ... 3.0 ms every 0.5
(labelled at whole ms).
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_stacked(image, at, ['0.0', '0.5', '1.0', '1.5', '2.0', '2.5', '3.0'])
