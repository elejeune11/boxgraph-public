"""Fig. 3 A (PDF p. 8): measured normalized Po (tail currents) against voltage, filled circles
with SEM error bars. The labels are the printed tick labels, lowest first. Method: _common.py.
The model curves (line half-width about 12 px at 1200 dpi) are thinner than the markers
(radius 26-31 px), and where the four superimposed curves are steep their ink is at most 21 px
deep, so ink farther than 23 px from paper is only inside markers."""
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
    for m in sorted(F.disks(cal, core=23, min_area=8, min_R=24), key=lambda m: m["col"]):
        note = ""
        if m["col"] - cal.ya1 < 1.5 * m["R"]:
            note = "marker cut by the y axis: its centre is pulled to the right and up"
        out.append(F.marker_reading(cal, m, 4 + cal.mis, stop=(0, cal.xa0 - 1), note=note))
    return out
