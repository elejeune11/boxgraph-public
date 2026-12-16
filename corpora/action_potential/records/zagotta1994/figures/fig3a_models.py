"""Fig. 3 A (PDF p. 8): the superimposed model curves (the legend: one model of each of the five
classes, "essentially indistinguishable"). Read at the x positions asked, which lie half-way
between the data points (odd mV), so no marker or error bar is in the column. In each column
the ink runs inside the plot are listed; the curve is the longest run, its centre the value and
its half-length (at least half the 24 px line width) plus the calibration misfit the interval:
the interval covers the whole bundle, so every one of the superimposed curves lies within it.
Method: _common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
X_LABELS = [-60, -50, -40, -30, -20, -10, 0]


def read(image, at):
    cal = F.Cal(image, Y_LABELS, X_LABELS)
    out = []
    for x in at:
        rs = F.column_runs(cal, cal.col(x), min_len=4)
        if not rs:
            out.append({"x": x, "y": None, "note": "no ink in the column"})
            continue
        s, e = max(rs, key=lambda se: se[1] - se[0])
        note = f"run rows {s}-{e - 1}" + (f"; {len(rs)} runs, the longest taken" if len(rs) > 1 else "")
        out.append(F.curve_value(cal, x, s, e, 24, note))
    return out
