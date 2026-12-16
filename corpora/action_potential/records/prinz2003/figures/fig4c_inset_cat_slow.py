"""Fig. 4C inset (p. 7): cat for slow spikers. See _inset.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _inset as I  # noqa: E402


def read(image, at):
    return I.read_inset(image, at)
