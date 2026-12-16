"""Fig. 6c (p. 7): the thin (lambda = 200) curve labelled k_s = infinity. Reading code shared in fig56_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig56_common", Path(__file__).with_name("fig56_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

YLABELS = [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]  # printed y labels, bottom to top
XLABELS = [0, 200, 400, 600, 800, 1000]  # printed Delta t labels
# Delta t: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {200: (1, 0), 300: (1, 0), 400: (2, 0), 500: (2, 0), 600: (3, 0), 700: (3, 0), 800: (4, 0)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC, YLABELS, XLABELS, side='left', erode=0)
