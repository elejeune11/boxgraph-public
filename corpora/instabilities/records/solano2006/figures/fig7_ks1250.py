"""Fig. 7 (p. 7): the k_s = 1250 shape, line with filled circle markers. Reading code shared in fig7_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig7_common", Path(__file__).with_name("fig7_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

# x: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {0.05: (4, 1), 0.1: (4, 1), 0.15: (4, 1), 0.2: (4, 1), 0.25: (5, 1), 0.35: (4, 2), 0.5: (3, 1), 0.55: (3, 1), 0.65: (6, 3), 0.75: (5, 1), 0.8: (4, 1)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC)
