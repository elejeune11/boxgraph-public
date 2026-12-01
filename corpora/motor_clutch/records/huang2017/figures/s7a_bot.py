"""Fig. S7A (bottom): red squares, fraction of filaments with the barbed (+) end forward against position,
simulation with the symmetric catch bond. Ticks: x -8 ... 0 every 2; fraction 0 ... 1 every 0.2 (the
dashed line at 0.5 leaves the axis like a tick and is dropped as off the even spacing)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402


def read(image, at):
    return _mat.read_markers(image, [-8, -6, -4, -2, 0], [0, 0.2, 0.4, 0.6, 0.8, 1.0], "red")
