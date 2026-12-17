"""Fig. S10 c / d: the blue bars (post. pred.: mean +- SD of ten posterior predictive samples, standard prior)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figS10_bars as B  # noqa: E402


def read(image, at):
    return B.read_series(image, B.BLUE, True)
