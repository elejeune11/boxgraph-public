"""Fig. S1B: blue line, survival proportion of the low-force T12 vinculin binding events (n = 126) against
lifetime. Ticks (inward): lifetime 0.2 ... 2.2 every 0.2 (2.4 and 2.6 lie under the blue line);
survival 0 ... 0.7 every 0.1 (0.8 ... 1 lie under the blue line, which runs up the axis there)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402

X = [round(0.2 * k, 1) for k in range(1, 12)]
Y = [round(0.1 * k, 1) for k in range(0, 8)]


def read(image, at):
    return _mat.read_curve(image, at, X, Y, "blue", margin=0)
