"""Fig. 6e bottom: conditional correlations of the seven H-conductance / synapse pairs; medians with whiskers (min, max); method in _box.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_box", Path(__file__).with_name("_box.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)


def read(image, at):
    return B.read_boxes(image, at)
