"""Fig. 1F (PDF p. 4): the red exponential fit to the normalized FRAP recovery of one cell

Read by `read_colour_band` in _kit2.py (method and intervals in its docstring): the red line is
covered in places by the black circles of the data, so it is read as the median row of the red ink
in a narrow band of columns at each x. CONFIG holds only what the code cannot find by itself: the
printed tick labels, the ink colour of the curve, and a value (0.17) above which red ink is the
legend's line, not the curve.
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit2.py")
# the x ticks at 7 and 8 are not found (the mobile-fraction arrow and the axis end): labels 0-6 are matched
CONFIG = {'ylabels': [0, 0.05, 0.1, 0.15, 0.2], 'xlabels': [0, 1, 2, 3, 4, 5, 6], 'rgb': [230, 0, 0], 'tol': 90, 'y_max': 0.17, 'band': 4, 'min_px': 10}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit2", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_colour_band(image, at, CONFIG)
