"""Fig. 1(A): the Markov-chain voltage trace (6,000 Na+ and 1,800 K+ channels, I = 0), V against time.

Calibration from the crop: the x axis is the long horizontal line, its inward ticks are 30, 60 and 90 ms
(the leftmost is the y axis itself); the y axis ticks are 100 and 50 mV (the 0 mV tick is hidden under the
trace), fitted by a line. The trace is the only black stroke inside the box; at each time it is read at
the centre of the stroke, and on the steep upstroke at the row where the stroke's horizontal midpoint
passes the column (helpers in _g.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_g", Path(__file__).with_name("_g.py"))
_g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_g)


def read(image, at):
    m = _g.masks(image)
    xr, yc, tr, tc, top, right = _g.axes(image)
    xt = _g.xticks(image, top, yc - 20, image.shape[1])
    yt = _g.yticks(image, right, 0, top - 30)
    xa, xb, xmis = _g.fit(xt[:3], [30, 60, 90])          # time (ms) = xa + xb * column
    ya, yb, _ = _g.fit(yt[:2], [100, 50])                 # V (mV) = ya + yb * row
    thick = 17
    out = []
    for t in at:
        col = (t - xa) / xb
        c = int(round(col))
        tv = _g.trace_value(m["black"], c, 40, top - 4, thick)
        if tv is None:
            out.append({"x": t, "y": None, "note": "no trace found in this column"})
            continue
        row, half = tv
        v = ya + yb * row
        # interval: the stroke half-width (or the steep-segment spread) plus half a column of timing
        # and the calibration resolution (one pixel on each axis)
        dv = abs(yb) * (half + 1.0)
        out.append({"x": t, "y": v, "lo": v - dv, "hi": v + dv, "px": [c, row],
                    "px_lo": row - half, "px_hi": row + half})
    return out
