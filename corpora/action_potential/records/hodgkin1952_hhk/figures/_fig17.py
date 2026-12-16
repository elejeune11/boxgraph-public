"""Shared calibration and tracing for Fig. 17 (p. 23), rendered at 1200 dpi.

Six traces in three rows (A, B, C left; alpha, beta, gamma right). Each row has one scale bar at the
far left, a '[' labelled 20 mV (the B row's bar is about four times taller: records B and beta are
at higher gain); the bar applies to both traces of its row, which start at the same level. The bar's
cap rows are where the bar component is widest within 40 px of each end.

Time: two axes at the bottom, one under each column, each a horizontal line with tick stubs standing
up from it, labelled 0, 2, ... 14 msec (matched left to right; the last stub, at the axis end, is
unlabelled and not used). Time = least-squares fit of tick column on label; misfit reported.

Each trace is the largest connected component in its row and column. Its zero is its own level
before the step (median centre row over t = 1 to 3 ms), so every value is the change from that
level, upward positive, as drawn. Interval: 3 px centring, half the excess thickness where the line
is thicker than its own width (steep parts), slope x time uncertainty, the spread of the baseline
rows, and a 3 px uncertainty at each bar cap carried as a relative scale error.
"""
import numpy as np
from scipy import ndimage as ndi


def _runs(v):
    idx = np.nonzero(v)[0]
    if idx.size == 0:
        return []
    out, s = [], idx[0]
    for p, q in zip(idx[:-1], idx[1:]):
        if q - p > 1:
            out.append((s, p))
            s = q
    out.append((s, idx[-1]))
    return out


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    lab, n = ndi.label(dark)
    objs = ndi.find_objects(lab)
    # scale bars: components in the left 10% taller than 200 px
    bars = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        if sl[1].stop < 0.1 * W and h > 200:
            m = lab[sl] == i + 1
            wid = m.sum(axis=1)
            top = sl[0].start + int(np.argmax(wid[:40]))
            bot = sl[0].start + h - 40 + int(np.argmax(wid[-40:]))
            bars.append((top, bot))
    bars.sort()
    if len(bars) != 3:
        raise ValueError("expected 3 scale bars, found %d" % len(bars))
    # time axes: the two widest components in the bottom quarter
    axes = []
    for i, sl in enumerate(objs):
        w = sl[1].stop - sl[1].start
        h = sl[0].stop - sl[0].start
        if sl[0].start > 0.7 * H and w > 0.3 * W and h < 120:
            axes.append((sl[1].start, i))
    axes.sort()
    if len(axes) != 2:
        raise ValueError("expected 2 time axes, found %d" % len(axes))
    tfits = []
    for _, i in axes:
        sl = objs[i]
        m = lab[sl] == i + 1
        rows = m.sum(axis=1)
        line = int(np.argmax(rows))                 # the axis line's row in the component
        above = m[max(line - 40, 0):max(line - 15, 1)].any(axis=0)   # stubs standing up from the line
        cols = [0.5 * (a + b) + sl[1].start for a, b in _runs(above)]
        if len(cols) < 9:
            raise ValueError("expected at least 9 tick stubs, found %d" % len(cols))
        cols = np.array(sorted(cols)[:8])           # labelled 0 ... 14
        lab_t = np.arange(8) * 2.0
        a, b = np.polyfit(lab_t, cols, 1)           # column = a t + b
        mis = float(np.max(np.abs(np.polyval([a, b], lab_t) - cols)))
        tfits.append((float(a), float(b), mis, sl[1].start, sl[1].stop))
    return {"dark": dark, "lab": lab, "objs": objs, "bars": bars, "t": tfits, "W": W}


def trace_mask(cal, row, col):
    """The largest component lying in the row's band (between this bar's top and the next bar's
    top) and the column's half."""
    bars = cal["bars"]
    r0 = bars[row][0] - 200
    r1 = bars[row + 1][0] - 200 if row < 2 else bars[2][1] + 600
    c0, c1 = cal["t"][col][3], cal["t"][col][4]
    best, size = None, 0
    for i, sl in enumerate(cal["objs"]):
        if sl[0].start >= r0 and sl[0].stop <= r1 and sl[1].start >= c0 - 50 and sl[1].stop <= c1 + 80:
            s = int((cal["lab"][sl] == i + 1).sum())
            if s > size and (sl[1].stop - sl[1].start) > 0.5 * (c1 - c0):
                best, size = i + 1, s
    if best is None:
        raise ValueError("no trace in row %d column %d" % (row, col))
    return cal["lab"] == best


def read_trace(image, at, row, col):
    cal = calibrate(image)
    mask = trace_mask(cal, row, col)
    a, b, tmis, _, _ = cal["t"][col]
    top, bot = cal["bars"][row]
    k = 20.0 / (bot - top)                          # mV per px
    dk = (3.0 * np.sqrt(2)) / (bot - top)           # relative scale error
    cols = np.nonzero(mask.any(axis=0))[0]
    cmin, cmax = int(cols.min()), int(cols.max())
    base = []
    for t in np.arange(1.0, 3.01, 0.1):
        c = int(round(a * t + b))
        rs = _runs(mask[:, c])
        if rs:
            r = max(rs, key=lambda z: z[1] - z[0])
            base.append(0.5 * (r[0] + r[1]))
    base_row = float(np.median(base))
    base_sd = float(np.std(base))
    width = float(np.median([max(r[1] - r[0] + 1 for r in _runs(mask[:, int(round(a * t + b))]))
                             for t in np.arange(1.0, 3.01, 0.25)]))
    out = []
    for t in at:
        t = float(t)
        c = int(round(a * t + b))
        if c <= cmin + 3 or c >= cmax - 3:
            out.append({"x": t, "y": None, "note": "beyond the end of the trace"})
            continue
        rs = _runs(mask[:, c])
        if not rs:
            out.append({"x": t, "y": None, "note": "no trace pixels in this column"})
            continue
        r = max(rs, key=lambda z: z[1] - z[0])
        row_c = 0.5 * (r[0] + r[1])

        def centre(cc):
            q = _runs(mask[:, cc])
            if not q:
                return None
            z = min(q, key=lambda z: abs(0.5 * (z[0] + z[1]) - row_c))
            return 0.5 * (z[0] + z[1])
        rl, rr = centre(c - 15), centre(c + 15)
        dr = 0.0 if rl is None or rr is None else (rr - rl) / 30.0
        expected = width * float(np.sqrt(1 + dr * dr))
        thick = r[1] - r[0] + 1
        dpx = 3.0 + base_sd + abs(dr) * (3.0 + tmis)
        note = ("%d px run (line %.0f px); zero = level before the step (row %.0f, sd %.1f px); "
                "20 mV = %d px; interval: 3 px, baseline sd, slope x (3 + %.1f px tick misfit)"
                % (thick, width, base_row, base_sd, bot - top, tmis))
        if thick > 1.4 * expected:
            dpx += 0.5 * (thick - expected)
            note += ", half the excess thickness"
        y = (base_row - row_c) * k
        dy = dpx * k + abs(y) * dk
        note += ", bar-cap scale error"
        out.append({"x": t, "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(row_c)], "px_lo": float(row_c + dy / k), "px_hi": float(row_c - dy / k),
                    "note": note})
    return out
