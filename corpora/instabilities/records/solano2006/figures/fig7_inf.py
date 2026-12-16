"""Fig. 7 (p. 7): the k_s = infinity (bi-pinned) shape, solid line with x markers (top curve away from mid-span). Reading code shared in fig7_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig7_common", Path(__file__).with_name("fig7_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

# x: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {0.05: (4, 0), 0.1: (4, 0), 0.15: (4, 0), 0.2: (4, 0), 0.25: (5, 0), 0.3: (4, 0), 0.35: (4, 0), 0.65: (6, 1), 0.7: (4, 0), 0.75: (5, 0), 0.8: (4, 0)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC)
