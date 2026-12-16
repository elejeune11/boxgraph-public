"""Fig. 14: crosses, axon 28 (V1 = -28 mV). At V2 = 0 every series meets at 1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (45, 100), "dot": 12, "cross": 30, "plus": 45}
MARKS = [
    ("dot", (1533, 1953), 8, "axon 28: the V2 = 0 cluster of all four series"),
    ("cross", (2026, 1822), 0, "axon 28"),
]


def read(image, at):
    return S.read_series(image, 3, MARKS, SIZES)
