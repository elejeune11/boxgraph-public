"""Supplementary Fig. 15a, series 750 (high HAVDI), light orange markers. Reading code in _common.py; the tick
labels are the printed ones, matched to the tick marks found in the image."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def read(image, at):
    return C.read_markers(image, at, "high", [0, 10, 20, 30, 40], ["0.000001", "0.00001", "0.0001", "0.001"])
