"""Fig. 6d (p. 7): the thin (lambda = 200) curve labelled k_s = 1250. Reading code shared in fig56_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig56_common", Path(__file__).with_name("fig56_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

YLABELS = [-1.0, -0.8, -0.6, -0.4, -0.2, 0.0]  # printed y labels, bottom to top
XLABELS = [0, 200, 400, 600, 800, 1000]  # printed Delta t labels
# Delta t: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {350: (2, 0), 400: (2, 0), 450: (2, 0), 500: (2, 0), 600: (3, 1), 700: (3, 1), 800: (4, 2)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC, YLABELS, XLABELS, side='left', erode=0)
