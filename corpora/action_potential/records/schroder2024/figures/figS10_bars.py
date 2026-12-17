"""Fig. S10 c / d: grouped bars of ten normalized summary statistics (x = 1..10: mean, std., skew, kurtosis,
resting potential, std. of resting pot., number AP, peak amplitude, first ISI, mean ISI). y is calibrated
on the ticks -1, 0, 1, 2. One file per series (colour); the panel is chosen by the crop."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

RED = (214, 39, 40)
BLUE = (31, 119, 180)
PURPLE = (148, 103, 189)


def read_series(image, rgb, error_bars):
    return L.read_grouped_bars(image, [-1.0, 0.0, 1.0, 2.0], 10, rgb, tol=40, error_bars=error_bars)
