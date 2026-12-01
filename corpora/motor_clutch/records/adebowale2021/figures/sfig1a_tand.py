"""Supplementary Fig. 1a: loss tangent (mean +- s.e.m.), open bars 0 fast (blue), 1 med. (orange), 2 slow (green),
3 elastic (red, near zero), linear y."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bars as B  # noqa: E402

YLABELS = ["0.20", "0.15", "0.10", "0.05", "0.00"]   # top to bottom


def read(image, at):
    return B.open_bars(image, ["#0000fa", "#fa7d0a", "#118a03", "#ff0000"], YLABELS, yscale="linear", tol=70)
