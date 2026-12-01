"""Fig. 4h: HT-1080 speed on fast IPN, Ctrl (0), -Arp2/3 (1), -Rac1 (2), +Lat. A (3), dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["2.5", "2.0", "1.5", "1.0", "0.5", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=4)
