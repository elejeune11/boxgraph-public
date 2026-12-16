"""Fig. 7 (p. 7): the k_s = 750 shape, thin solid line without markers. Reading code shared in fig7_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig7_common", Path(__file__).with_name("fig7_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

# x: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {0.05: (4, 2), 0.1: (4, 2), 0.15: (4, 2), 0.25: (5, 3), 0.3: (4, 2), 0.35: (4, 3), 0.55: (3, 2), 0.65: (6, 4), 0.7: (4, 2), 0.75: (5, 3), 0.8: (4, 2)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC)
