"""Fig. 3D: grey open circles, fraction of filaments with the barbed (+) end forward against position, control
simulation in which vinculin's kinetics do not depend on actin polarity. Same axes as fig3d_squares.
The two rose-plot insets are removed before the circles are looked for."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402

X = [-12, -10, -8, -6, -4, -2, 0]
Y = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def read(image, at):
    return _mat.read_rings(image, X, Y)
