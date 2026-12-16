"""Fig. 4 (p. 8): model bars (4th to 7th, labelled M0 = 1, 2, 4, 8), total height: flowing
arterioles and capillaries. See _fig4.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig4 as F  # noqa: E402

BAR_OF = {1.0: 4, 2.0: 5, 4.0: 6, 8.0: 7}  # the labels under the bars


def read(image, at):
    return F.read(image, at, BAR_OF, "total")
