"""Shared reading code for Fig. 9 C (PDF p. 21): cumulative first-latency distributions at -40, 0 and
+50 mV, the observed distribution (thick line, a staircase of the measured latencies) and the Fig. 7
model's prediction (thin line) drawn over each other. Calibration: _common.py (y ticks 0.0 to 1.0
pointing left, the 0.0 tick being the x axis extended left; x ticks 0 to 50 ms pointing down).

The scan is a coarse bitmap (about 13 px of the 2000 dpi render per scan pixel), so the lines are
blocky. In a column, the ink runs inside the plot are listed from the top; the curve is the topmost
group of runs lying within 60 px of each other (the panel's voltage label lies below the curve
wherever it is read). Where that group is one run, the thick and thin lines overlap there and the
value is the run's middle, its interval the whole run (both lines) plus the misfit; where it is two
runs, the thicker one is the observed thick line. On the steep rise the run is long and the
interval correspondingly wide."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
X_LABELS = [0, 10, 20, 30, 40, 50]


def read_curve(image, at, x_labels=X_LABELS, major=0.7, min_tick=6):
    cal = F.Cal(image, Y_LABELS, x_labels, major=major, min_tick=min_tick)
    out = []
    for x in at:
        rs = F.column_runs(cal, cal.col(x), min_len=3)
        if not rs:
            out.append({"x": x, "y": None, "note": "no ink in this column"})
            continue
        group = [rs[0]]
        for s, e in rs[1:]:
            if s - group[-1][1] <= 60:
                group.append((s, e))
            else:
                break
        if len(group) == 1:
            s, e = group[0]
            out.append(F.curve_value(cal, x, s, e, 14, f"one run, rows {s}-{e - 1}: thick and thin lines together"))
        else:
            s, e = max(group, key=lambda ab: ab[1] - ab[0])
            out.append(F.curve_value(cal, x, s, e, 14,
                                     f"thickest of {len(group)} runs, rows {s}-{e - 1} (the observed line)"))
    return out
