"""Fig. 14: filled dots, axon 24 (V1 = -84 mV). At V2 = 0 every series meets at 1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_scatter", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scatter.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

SIZES = {"circle": (45, 100), "dot": 12, "cross": 30, "plus": 45}
MARKS = [
    ("dot", (545, 2154), 0, "axon 24"),
    ("dot", (869, 2156), 2, "axon 24, below the plus"),
    ("dot", (1202, 2149), 0, "axon 24"),
    ("dot", (1533, 1953), 8, "axon 24: the V2 = 0 cluster of all four series"),
    ("dot", (2205, 1762), 8, "axon 24, inside the plus and circle"),
]


def read(image, at):
    return S.read_series(image, 3, MARKS, SIZES)
