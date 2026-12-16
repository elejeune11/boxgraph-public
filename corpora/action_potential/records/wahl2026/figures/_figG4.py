"""Fig. G-4 (page 32): running-best median -log p(xo|m) against total LLM tokens, one
panel per task; red ModelSMC, dark blue ModelSMC N=1, yellow FunSearch+, each with a
light 90% CI band.

Calibration: axis lines and tick marks from the image; the x ticks are matched to the
printed labels times the printed multiplier 1e6, the y ticks to the printed labels
(top to bottom). The y axis of the SIR panel runs from -30000 to -60000.

Lines: pixels within RGB distance 45 of the line colour (the light CI bands are far from
it). On a column the line's value is the centre of its colour run; columns where the run
is longer than twice the line's thickness (a vertical step of the stepped curve) are
moved right until the run is short again.
- curve: the line is read at 40 columns evenly spaced from its first to its last column
  (x values found in the image, so `at` is empty);
- end: the line's last column; its value is the median centre over the last 20 columns
  (the line is flat there), the interval the half thickness plus the misfit and the
  spread of those centres.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)

COLORS = {"modelsmc": (200, 96, 112), "n1": (48, 32, 136), "funsearch": (216, 200, 112)}
Y_LABELS = {
    "sir": [-30000, -35000, -40000, -45000, -50000, -55000, -60000],
    "hh": [260, 250, 240, 230],
    "kidney": [50, 48, 46, 44, 42, 40, 38],
}
X_LABELS = {"sir": [0, 1, 2, 3, 4], "hh": [0, 1, 2, 3, 4, 5, 6, 7, 8], "kidney": [0, 2, 4, 6, 8]}


def calibrate(image, panel):
    d = image.max(axis=2) < 60
    xa, ya = W.x_axis(d), W.y_axis(d)
    xax = W.axis_from(W.x_ticks(d, xa, max_len=60), [v * 1e6 for v in X_LABELS[panel]])
    yax = W.axis_from(W.y_ticks(d, ya, max_len=60), Y_LABELS[panel])
    return xax, yax, xa, ya


def _line(image, panel, method):
    xax, yax, xa, ya = calibrate(image, panel)
    m = W.color_mask(image, COLORS[method], 45)
    m[xa[0] - 2:, :] = False
    m[:, : ya[1] + 3] = False
    cols = np.flatnonzero(m.any(axis=0))
    runs = {}
    for c in range(cols.min(), cols.max() + 1):
        rr = W._runs(m[:, c])
        if rr:
            runs[c] = max(rr, key=lambda r: r[1] - r[0])
    thick = float(np.median([e - s for s, e in runs.values()]))
    return xax, yax, m, runs, thick, int(cols.min()), int(cols.max())


def _centre(runs, c, thick, last):
    while c <= last:
        if c in runs and runs[c][1] - runs[c][0] <= 2 * thick:
            return c, (runs[c][0] + runs[c][1]) / 2
        c += 1
    return None


def read_curve(image, at, panel, method):
    xax, yax, m, runs, thick, first, last = _line(image, panel, method)
    mis = W.misfit_value(yax)
    out = []
    for c0 in np.linspace(first + 3, last - 3, 40):
        got = _centre(runs, int(round(c0)), thick, last)
        if got is None:
            continue
        c, r = got
        x = xax.to_value(c + 0.5)
        y = yax.to_value(r)
        dy = thick / 2 * abs(yax.b) + mis
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c + 0.5, r],
                    "note": "centre of the line's colour run"})
    return out


def read_end(image, at, panel, method):
    xax, yax, m, runs, thick, first, last = _line(image, panel, method)
    mis = W.misfit_value(yax)
    cs = [c for c in range(last - 20, last + 1) if c in runs and runs[c][1] - runs[c][0] <= 2 * thick]
    rs = np.array([(runs[c][0] + runs[c][1]) / 2 for c in cs])
    r = float(np.median(rs))
    y = yax.to_value(r)
    dy = (thick / 2 + float(rs.max() - rs.min()) / 2) * abs(yax.b) + mis
    x = xax.to_value(last + 1)
    return [{"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [last + 0.5, r],
             "note": f"right end of the line (last coloured column {last}); median centre over its last 20 columns"}]
