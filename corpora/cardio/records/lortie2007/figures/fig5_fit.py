"""Fig. 5 (PDF p. 5): 82Rb MBF against 13N-ammonia MBF; the solid black line, the best-fit line
to the data (slope and intercept not printed). The dashed black line is the identity; the
dotted 95% bounds are light grey and drop out of the dark mask (see _lortie.black_mask).
From MBF 2 upward the solid line lies below the dashed one, clear of it by more than a line
width: in each column the solid line is the lowest dark run at least 12 px tall (a line, not a
dot of the dotted bounds, which are 8 px; the subject numbers are coloured and excluded).
Below 2 the two lines touch and are not read; the line's end at 5 is not read either.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 1, 2, 3, 4, 5]
Y_LABELS = [0, 1, 2, 3, 4, 5]


def read(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS)
    m = F.black_mask(image)
    out = []
    for x in at:
        c = int(round(F.col_of(cal, float(x))))
        rows, halfs = [], []
        for cc in range(c - 3, c + 4):
            col = m[:, cc].copy()
            col[cal["r0"] - 90:] = False
            runs = [(s, e) for s, e in F._runs(col) if e - s >= 12]  # a line, not a dot of a dotted bound
            if not runs:
                continue
            s, e = max(runs, key=lambda t: t[0])
            rows.append((s + e - 1) / 2.0)
            halfs.append((e - s) / 2.0)
        if not rows:
            out.append({"x": float(x), "y": None, "note": "line not found"})
            continue
        row = float(np.mean(rows))
        err = float(max(halfs)) + (max(rows) - min(rows)) / 2.0 + cal["mis"]
        y = F.y_of(cal, row)
        dy = abs(cal["by"]) * err
        out.append({"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), row], "px_lo": row - err, "px_hi": row + err,
                    "note": f"lowest dark run, centre row {row:.1f}; +/- {err:.1f} px"})
    return out
