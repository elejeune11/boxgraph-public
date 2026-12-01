"""Fig. 5d: the 5 pN series (purple open circles with SEM error bars); see _fig5d."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig5d  # noqa: E402


def read(image, at):
    return _fig5d.read(image, "5")
