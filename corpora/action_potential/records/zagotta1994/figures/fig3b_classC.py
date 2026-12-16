"""Fig. 3 B (PDF p. 8): the thin curve, the class C prediction, which the legend says is the
one that departs from the others ("except for that made by the class C model"). Below about
-56 mV it runs above (to the left of) the thick bundle of the other four; it is the topmost ink
run in each column there. Read at odd mV, half-way between the data points. Log10 y axis.
Method: _common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.001, 0.01, 0.1, 1]
X_LABELS = [-80, -70, -60, -50, -40, -30, -20]


def read(image, at):
    cal = F.Cal(image, Y_LABELS, X_LABELS, ylog=True)
    out = []
    for x in at:
        rs = F.column_runs(cal, cal.col(x), min_len=3)
        if not rs:
            out.append({"x": x, "y": None, "note": "no ink in the column"})
            continue
        s, e = rs[0]
        note = f"topmost of {len(rs)} runs, rows {s}-{e - 1}"
        out.append(F.curve_value(cal, x, s, e, 8, note))
    return out
