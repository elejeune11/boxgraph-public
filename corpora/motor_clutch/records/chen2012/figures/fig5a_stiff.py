"""Fig. 5 A: blue open squares (kmol > 0.5 pN/nm), short-lifetime means with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {"xlabels": [0, 10, 20, 30, 40], "ylabels": [0, 0.5, 1.0, 1.5, 2.0], "colour": "blue", "shape": "square",
          "size": 92, "half": 58}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
