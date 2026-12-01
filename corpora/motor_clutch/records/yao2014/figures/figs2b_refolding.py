"""Fig. S2b: the blue open circles (refolding rates, ln K) with their 95% confidence bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _s2b  # noqa: E402


def read(image, at):
    return _s2b.read_series(image, "blue")
