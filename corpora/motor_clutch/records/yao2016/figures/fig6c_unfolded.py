"""Fig. 6c: the orange-red line's vertices with s.d. error bars, simulated average number of unfolded
domains (right axis); see fig6c_common."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig6c_common  # noqa: E402


def read(image, at):
    return fig6c_common.read(image, "orange")
