"""Fig. 6d (p. 7): the thick (lambda = 50) curve labelled k_s = infinity. Reading code shared in fig56_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig56_common", Path(__file__).with_name("fig56_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

YLABELS = [-1.0, -0.8, -0.6, -0.4, -0.2, 0.0]  # printed y labels, bottom to top
XLABELS = [0, 200, 400, 600, 800, 1000]  # printed Delta t labels
# Delta t: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {20: (2, 1), 25: (2, 1), 35: (3, 2), 40: (3, 2), 50: (4, 3), 55: (4, 3)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC, YLABELS, XLABELS, side='left', erode=0)
