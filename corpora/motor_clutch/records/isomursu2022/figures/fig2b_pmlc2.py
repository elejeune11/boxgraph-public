"""Fig. 2b: p-MLC2/MLC2, mean ± s.d. (bars)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_bars(image, ["2", "1", "0"], min_len=100, by_ticks=True)
