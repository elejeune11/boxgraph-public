"""Supplementary figure 1 (PDF p. 9): the upper whisker cap of each box (x 1 = White (grey box), 2 = Black and Asian (white box)).
Read by the shared code in _kit.py (read_boxes): y calibrated on the centres of the eleven tick labels
(the axis has no tick marks); boxes found as three long horizontal lines with common ends."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

YLABELS = [0.0, 200.0, 400.0, 600.0, 800.0, 1000.0, 1200.0, 1400.0, 1600.0, 1800.0, 2000.0]   # y tick labels as printed


def read(image, at):
    return K.read_boxes(image, at, YLABELS, "whisker_hi")
