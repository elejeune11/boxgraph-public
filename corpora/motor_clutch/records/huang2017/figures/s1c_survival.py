"""Fig. S1C: blue line, survival proportion of the low-force Vt binding events (n = 149; an 8 s event is not
shown) against lifetime. Ticks (inward): lifetime 0 (the corner) and 0.2 ... 2.2 every 0.2, then the
axis-end tick at 3.0 (2.4 ... 2.8 lie under the blue line); survival 0.1 ... 0.9 every 0.1."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402

X = [round(0.2 * k, 1) for k in range(0, 12)] + [3.0]
Y = [round(0.1 * k, 1) for k in range(1, 10)]


def read(image, at):
    return _mat.read_curve(image, at, X, Y, "blue", margin=0)
