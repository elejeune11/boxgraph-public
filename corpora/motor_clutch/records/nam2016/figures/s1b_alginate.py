"""Supp. Fig. S1B: the alginate filled squares (colour as in the legend).
Axes calibrated from the image (x axis from its tick marks, y axis from its tick marks), matched to the printed labels
x [0, 10, 20, 30, 40], y [0, 0.2, 0.4, 0.6, 0.8]. Method: _mk.read_at (see _mk.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_at(image, at=at, rgb=(254, 95, 0), xvals=[0, 10, 20, 30, 40], yvals=[0, 0.2, 0.4, 0.6, 0.8], legend_above=0.5, open_px=15, band=8, cover=[(117, 5, 153)])
