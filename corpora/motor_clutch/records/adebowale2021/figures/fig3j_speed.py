"""Fig. 3j: HT-1080 speed on fast IPN, siCtrl (0), siFSCN1 (1), siMYO-X (2), dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["4", "3", "2", "1", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=3)
