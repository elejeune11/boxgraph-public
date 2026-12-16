"""Fig. 12 B (PDF p. 25): the smooth line, the steady-state ON charge predicted by the model of
Fig. 7. Read half-way between the data columns (which are 10 mV apart), so no marker or bar is
in the column; the line is the only ink run there (if a stray run appears, the longest is
taken). Line width about 10 px at 1200 dpi. Method: _common.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
X_LABELS = [-100, -50, 0, 50, 100]


def read(image, at):
    cal = F.Cal(image, Y_LABELS, X_LABELS)
    out = []
    for x in at:
        rs = F.column_runs(cal, cal.col(x), min_len=3)
        if not rs:
            out.append({"x": x, "y": None, "note": "no ink in the column"})
            continue
        s, e = max(rs, key=lambda se: se[1] - se[0])
        note = f"run rows {s}-{e - 1}" + (f"; {len(rs)} runs, the longest taken" if len(rs) > 1 else "")
        out.append(F.curve_value(cal, x, s, e, 10, note))
    return out
