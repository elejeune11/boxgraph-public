"""Fig. S4b: the dashed light-grey 'prior' line (RMSE of prior predictive samples, 20-component additive
model), read at x positions that fall on a dash (a gap returns no value)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_line(image, at, "figS4b", (191, 191, 191), tol=30)
