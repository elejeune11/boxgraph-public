"""Fig. 14: open circles, axon 23 (V1 = -84 mV). At V2 = 0 every series meets at 1 (the
normalizing point); there the centre of the filled cluster is read, with a wider interval."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (45, 100), "dot": 12, "cross": 30, "plus": 45}
MARKS = [
    ("circle", (537, 1961), 0, "axon 23"),
    ("circle", (864, 2050), 4, "axon 23, plus drawn over it"),
    ("circle", (1206, 2066), 0, "axon 23"),
    ("dot", (1533, 1953), 8, "axon 23: the V2 = 0 cluster of all four series"),
    ("circle", (2205, 1730), 6, "axon 23, plus and dot drawn over it"),
    ("circle", (2540, 1428), 0, "axon 23"),
]


def read(image, at):
    return S.read_series(image, 3, MARKS, SIZES)
