"""Fig. S7B (bottom): red squares, fraction of filaments with the barbed (+) end forward against position,
simulation with the asymmetric slip bond. Ticks: x -15 ... -1 every 2 (labelled) and the axis end at 0
(half a spacing further); fraction 0 ... 1 every 0.2 (the dashed line at 0.5 is dropped as off the even
spacing)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402


def read(image, at):
    return _mat.read_markers(image, [-15, -13, -11, -9, -7, -5, -3, -1, 0], [0, 0.2, 0.4, 0.6, 0.8, 1.0], "red")
