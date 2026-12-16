"""Fig. 6C (p. 10), lower panel: tissue PO2 histogram, bar by bar (see _fig6.py)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig6  # noqa: E402


def read(image, at):
    return _fig6.read(image, at)
