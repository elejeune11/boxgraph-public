"""Fig. 7 (p. 7): the bi-clamped shape, line with filled triangle markers (lowest near the ends, steepest at mid-flank). Reading code shared in fig7_common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig7_common", Path(__file__).with_name("fig7_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

# x: (curves crossing that column, rank of this curve from the top, 0-based), as seen in the image
SPEC = {0.05: (4, 3), 0.1: (4, 3), 0.15: (4, 3), 0.25: (5, 2), 0.35: (4, 1), 0.65: (6, 2), 0.75: (5, 2), 0.8: (4, 3)}


def read(image, at):
    return _c.read_ranked(image, at, SPEC)
