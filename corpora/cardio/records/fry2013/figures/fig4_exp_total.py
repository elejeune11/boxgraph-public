"""Fig. 4 (p. 8): experimental bars (1st to 3rd, labelled Control, Dilated, Combined; read at
x = 1, 2, 3 in that order), total height: vessels observed flowing (Combined: the union).
See _fig4.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig4 as F  # noqa: E402

BAR_OF = {1.0: 1, 2.0: 2, 3.0: 3}  # Control, Dilated, Combined


def read(image, at):
    return F.read(image, at, BAR_OF, "total")
