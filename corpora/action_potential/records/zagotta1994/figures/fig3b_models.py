"""Fig. 3 B (PDF p. 8): the thick bundle of the class A, B, D and E predictions at low Po,
where it is apart from the thin class C curve (-63 to -57 mV). In each column it is the
bottom-most ink run (the thin curve lies above it there); read at odd mV, half-way between the
data points. Log10 y axis. Method: _common.py."""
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
        if len(rs) < 2:
            out.append({"x": x, "y": None, "note": f"{len(rs)} ink runs: the bundle is not apart from the thin curve"})
            continue
        s, e = rs[-1]
        out.append(F.curve_value(cal, x, s, e, 20, f"bottom-most of {len(rs)} runs, rows {s}-{e - 1}"))
    return out
