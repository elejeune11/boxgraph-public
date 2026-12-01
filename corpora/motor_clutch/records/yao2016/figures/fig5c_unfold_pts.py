"""Fig. 5c: blue open circles, R3 unfolding rates measured at constant forces (k = exp(ln k))."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig5c  # noqa: E402


def read(image, at):
    return _fig5c.points(image, "blue")
