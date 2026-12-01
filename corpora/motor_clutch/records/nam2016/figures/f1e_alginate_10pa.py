"""Fig. 1E: the green line (10Pa), strain against time in a creep and recovery test.
Axes calibrated from the image (tick marks), matched to the printed labels
x [0, 1000, 2000], y [0.0, 0.5, 1.0, 1.5, 2.0]. Method: _mk.read_curve (see _mk.py), traced in two segments: the creep
(3-285 s) and the recovery (310 s on); the vertical jumps between them are not read."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_curve(image, (28, 127, 0), [0, 1000, 2000], [0.0, 0.5, 1.0, 1.5, 2.0], at, [[3, 285, 150], [310, 2100, 1700]])
