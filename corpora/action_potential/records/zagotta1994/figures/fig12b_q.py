"""Fig. 12 B (PDF p. 25): measured steady-state ON charge (integrated ON gating currents,
normalized to the charge at depolarized voltages, averaged from 19 patches) against voltage:
filled circles with error bars. The x axis line lies below the 0.0 tick; the y ticks 0.0 to 1.0
are matched to their labels. Markers are about 29 px in radius at 1200 dpi, the model curve
about 10 px wide: ink deeper than 18 px is only inside markers. A lower bar end that reaches the
x axis line is cut by it. Method: _common.py."""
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
    for m in F.disks(cal, core=18, min_area=8, min_R=22):
        r = F.marker_reading(cal, m, 4 + cal.mis, stop=(0, cal.xa0 - 1))
        if r.get("bar_lo") is not None and "stop (bottom)" in r["note"]:
            r["note"] += "; lower bar end cut by the x axis line: it reaches at least that low"
        out.append(r)
    return out
