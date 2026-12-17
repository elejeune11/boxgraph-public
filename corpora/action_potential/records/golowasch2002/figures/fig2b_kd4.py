"""Fig. 2, right panel of the averaged neuron of Fig. 2B (p. 2): the Kd * 4 bar (right), 4 x gmaxKd. See _bars.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bars as H  # noqa: E402


def read(image, at):
    return H.read(image, at)
