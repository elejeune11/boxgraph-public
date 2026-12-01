"""Fig. 5 A: grey open diamonds (all lifetimes), short-lifetime means with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {"xlabels": [0, 10, 20, 30, 40], "ylabels": [0, 0.5, 1.0, 1.5, 2.0], "colour": "grey", "shape": "diamond",
          "size": 95, "half": 48}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
