"""Fig. 3D: red squares, fraction of filaments with the barbed (+) end forward against position, simulation
with the T12 vinculin directional catch bond. Ticks: x -12 ... 0 every 2; fraction 0.3 ... 0.9 every 0.1
(the 0.2 tick lies in the corner on the x axis line and is not separable)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402

X = [-12, -10, -8, -6, -4, -2, 0]
Y = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def read(image, at):
    return _mat.read_markers(image, X, Y, "red")
