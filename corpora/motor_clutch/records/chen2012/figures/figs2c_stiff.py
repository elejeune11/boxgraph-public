"""Fig. S2 C: blue open squares with SEM, relative molecular stiffness (left ordinate) versus KIM127 staining intensity (log axis; the decade ticks are the evenly spaced subset). The 0.0 tick sits off the even spacing of the others (it merges with the thick x axis) and is not used: y is calibrated on 0.2-1.2. Markers left of the y axis (the legend) are outside the crop."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [10, 100, 1000, 10000], 'ylabels': [0.2, 0.4, 0.6, 0.8, 1.0, 1.2], 'xscale': 'log10', 'colour': 'blue', 'shape': 'square', 'size': 104, 'half': 62, 'add_origin': [False, False], 'tick_minlen': 3}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
