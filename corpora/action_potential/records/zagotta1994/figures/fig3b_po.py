"""Fig. 3 B (PDF p. 8): the Fig. 3 A data on a log10 Po axis (filled circles with SEM bars).
Labels are the printed decade labels, lowest first (the 0.001 tick is the x axis line, which
runs left of the y axis); minor ticks are shorter and unused. Markers are 26-28 px deep at
1200 dpi, the thick model curve at most 19 px: ink deeper than 23 px is only inside markers.
A lower bar end that reaches the x axis (0.001) is cut by it and reported as reaching it.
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
    for m in F.disks(cal, core=23, min_area=8, min_R=24):
        r = F.marker_reading(cal, m, 4 + cal.mis, stop=(0, cal.xa0 - 1))
        if r.get("bar_lo") is not None and r["bar_lo"] <= cal.y(cal.xa0 - 1) * 1.05:
            r["note"] += "; lower bar end cut by the x axis (0.001): it reaches at least that low"
        out.append(r)
    return out
