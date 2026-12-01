"""Fig. S4A or B: the grey dashed line, the single exponential fitted to the survival of events at
6 +/- 0.5 pN, read on its dashes (the gaps between dashes and the stretches next to circles are not
read). Lifetime labels 0, 20, 40, 60; decade labels 10^0 ... 10^-3. The legend box is left out."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _s8  # noqa: E402


def read(image, at):
    return _s8.read_red(image, at, [0, 20, 40, 60], [0, -1, -2, -3], "grey")
