"""Fig. S10 c / d: the purple bars (post. pred. full prior: mean +- SD of ten posterior predictive samples
from the model trained on the fully connected model prior)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figS10_bars as B  # noqa: E402


def read(image, at):
    return B.read_series(image, B.PURPLE, True)
