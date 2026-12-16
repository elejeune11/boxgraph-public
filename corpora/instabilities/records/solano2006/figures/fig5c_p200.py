"""Fig. 5c (p. 6): the dashed (Bi-pinned) curve for lambda = 200. Reading code shared in fig56_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig56_common", Path(__file__).with_name("fig56_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

YLABELS = [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]  # printed y labels, bottom to top
XLABELS = [0, 200, 400, 600, 800, 1000]  # printed Delta t labels
# Delta t: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {100: (6, 4), 150: (8, 6), 200: (7, 5), 300: (6, 4), 400: (4, 2), 600: (2, 0), 700: (2, 0)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC, YLABELS, XLABELS, side='left', erode=5)
