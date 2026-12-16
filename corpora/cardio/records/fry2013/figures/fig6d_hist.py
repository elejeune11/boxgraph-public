"""Fig. 6D (p. 10), lower panel: tissue PO2 histogram, bar by bar (see _fig6.py).

The panel is clipped at the right in the paper's raster (no right frame line, the 100 tick cut
off), so the x axis is calibrated from the ticks 0 to 80.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig6  # noqa: E402


def read(image, at):
    return _fig6.read(image, at, open_right=True)
