"""Fig. 1 (p. 2): the KCa/3 column (middle): smallest and largest measured peak IKCa conductance divided by 3. See _fig1.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig1 as H  # noqa: E402


def read(image, at):
    return H.read_column(image, at, 1)
