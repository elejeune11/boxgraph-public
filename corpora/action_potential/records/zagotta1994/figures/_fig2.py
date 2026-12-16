"""Shared reading code for Fig. 2 A and B (PDF p. 6): five model curves per panel, with straight
leader lines from the curve labels (right of the curves, between Po 0.35 and 0.7) running
left to the curves. The outermost curves are read: the rightmost (lowest in a column) or the
leftmost (highest in a column), only at the x positions asked, which the caller chooses clear
of the leader lines and labels. In a column the ink runs inside the plot are listed; the chosen
curve is the bottom-most or topmost run. Where the curves come together (near Po 0 or 1) that
run may hold more than one curve: its whole extent, plus the calibration misfit, is the
interval, so the chosen curve lies within it. Line width about 10 px at 1200 dpi.
Method: _common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
X_LABELS = [-60, -50, -40, -30, -20]


def read_outer(image, at, which):
    cal = F.Cal(image, Y_LABELS, X_LABELS)
    out = []
    for x in at:
        rs = F.column_runs(cal, cal.col(x), min_len=3)
        if not rs:
            out.append({"x": x, "y": None, "note": "no ink in the column"})
            continue
        s, e = rs[-1] if which == "bottom" else rs[0]
        out.append(F.curve_value(cal, x, s, e, 10, f"{which}-most of {len(rs)} runs, rows {s}-{e - 1}"))
    return out
