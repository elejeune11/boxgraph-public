"""Fig. 5B (p. 5): medians of mean open duration, boxes 1-5 left to right (ShB, D22-30, D17-30,
D16-30, D6-46). y ticks 0 ... 6 ms. The x axis line is skipped when finding the boxes.
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ['0', '1', '2', '3', '4', '5', '6'], skip_bottom_axis=True)
