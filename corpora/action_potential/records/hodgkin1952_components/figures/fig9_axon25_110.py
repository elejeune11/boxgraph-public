"""Fig. 9: filled dots, axon 25, V1 = -110 mV. At V2 = 0 every series meets at 1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (40, 90), "dot": 12, "cross": 28, "plus": 40}
MARKS = [
    ("dot", (558, 2016), 2, "axon 25 (-110 mV), drawn smaller than the other dots", 6),
    ("dot", (832, 1932), 10, "axon 25 (-110 mV), merged with the cross, circle and plus at -14 mV"),
    ("dot", (1116, 1655), 8, "axon 25 (-110 mV): the V2 = 0 cluster of all four series"),
    ("dot", (1397, 1368), 0, "axon 25 (-110 mV)"),
    ("dot", (1616, 663), 0, "axon 25 (-110 mV)"),
    ("dot", (1683, 890), 6, "axon 25 (-110 mV), touching the circle"),
    ("dot", (1969, 335), 0, "axon 25 (-110 mV)"),
]


def read(image, at):
    return S.read_series(image, 4, MARKS, SIZES)
