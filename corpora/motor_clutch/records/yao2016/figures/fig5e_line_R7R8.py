"""Fig. 5e: the green solid line, the Arrhenius-law fit to the R7-R8 refolding rates; see _fig5e."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig5e  # noqa: E402


def read(image, at):
    return _fig5e.line(image, "R7R8", at)
