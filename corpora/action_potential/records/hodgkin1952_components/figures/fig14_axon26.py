"""Fig. 14: plus signs, axon 26 (V1 = -84 mV). At V2 = 0 every series meets at 1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (45, 100), "dot": 12, "cross": 30, "plus": 40}
MARKS = [
    ("plus", (869, 2083), 4, "axon 26, circle above and dot below"),
    ("dot", (1533, 1953), 8, "axon 26: the V2 = 0 cluster of all four series"),
    ("plus", (2202, 1756), 6, "axon 26, circle and dot on it"),
]


def read(image, at):
    return S.read_series(image, 3, MARKS, SIZES)
