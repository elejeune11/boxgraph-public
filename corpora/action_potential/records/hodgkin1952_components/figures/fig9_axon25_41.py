"""Fig. 9: plus signs, axon 25, V1 = -41 mV. At V2 = 0 every series meets at 1 (the
normalizing point); there the centre of the cluster is read, with a wider interval."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (40, 90), "dot": 12, "cross": 28, "plus": 40}
MARKS = [
    ("plus", (843, 1959), 8, "axon 25 (-41 mV), in the cluster with a cross and a circle"),
    ("dot", (1116, 1655), 8, "axon 25 (-41 mV): the V2 = 0 cluster of all four series"),
]


def read(image, at):
    return S.read_series(image, 4, MARKS, SIZES)
