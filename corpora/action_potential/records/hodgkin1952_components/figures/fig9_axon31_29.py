"""Fig. 9: open circles, axon 31, V1 = -29 mV. At V2 = 0 every series meets at 1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (40, 90), "dot": 12, "cross": 28, "plus": 40}
MARKS = [
    ("circle", (812, 1978), 6, "axon 31 (-29 mV), in the cluster with a cross and a plus"),
    ("dot", (1116, 1655), 8, "axon 31 (-29 mV): the V2 = 0 cluster of all four series"),
    ("circle", (1715, 893), 6, "axon 31 (-29 mV), with a cross above and a dot beside"),
    ("circle", (2298, 347), 0, "axon 31 (-29 mV)"),
]


def read(image, at):
    return S.read_series(image, 4, MARKS, SIZES)
