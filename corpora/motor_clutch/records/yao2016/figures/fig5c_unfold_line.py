"""Fig. 5c: the blue solid line, the Bell's-model fit to the R3 unfolding rates (k = exp(ln k))."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig5c  # noqa: E402


def read(image, at):
    return _fig5c.line(image, "blue", at)
