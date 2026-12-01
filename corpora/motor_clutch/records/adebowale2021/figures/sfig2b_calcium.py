"""Supplementary Fig. 2b: intracellular calcium (Fluo3/Fura-red) on fast (0), slow (1), matrigel (2) and glass (3),
solid median lines (black in every category)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["2.5", "2.0", "1.5", "1.0", "0.5", "0.0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.scatter_medians(image, YLABELS, ncat=4)
