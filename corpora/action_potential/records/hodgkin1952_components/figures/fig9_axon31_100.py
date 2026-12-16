"""Fig. 9: crosses, axon 31, V1 = -100 mV. At V2 = 0 every series meets at 1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (40, 90), "dot": 12, "cross": 28, "plus": 40}
MARKS = [
    ("cross", (502, 2058), 0, "axon 31 (-100 mV)"),
    ("cross", (820, 1928), 8, "axon 31 (-100 mV), in the cluster with a circle and a plus"),
    ("dot", (1116, 1655), 8, "axon 31 (-100 mV): the V2 = 0 cluster of all four series"),
    ("cross", (1411, 1252), 0, "axon 31 (-100 mV)"),
    ("cross", (1711, 837), 4, "axon 31 (-100 mV), touching the circle below"),
]


def read(image, at):
    return S.read_series(image, 4, MARKS, SIZES)
