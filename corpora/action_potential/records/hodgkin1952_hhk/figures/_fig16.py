"""Shared calibration and tracing for Fig. 16 (p. 19), rendered at 900 dpi.

The figure is a drawn frame. Time ticks (every 10 usec, labels 0 ... 80 usec, matched left to right)
stand up from the bottom frame line and hang down from the top one; on the tracing the two rows of
ticks are not exactly above each other (the frame is slightly skewed), so the time of a point is
interpolated between the top and bottom tick fits according to its row. Current ticks point inward
from the left frame line: five above trace A's baseline (labels 1 ... 5 mA/cm2, matched bottom to
top) and five below trace B's baseline (labels -1 ... -5, matched top to bottom); each panel is
calibrated by its own five ticks. The panels' 0 labels have no tick of their own: they sit at the
traces' baselines.

Solid traces and dotted curves are told apart by connected components: the dots are small isolated
blobs (area below 600 px at this dpi); the traces are joined to the frame through their baselines and
form the large component. A dot that touches a trace merges with it; where that happens the trace
looks thicker in that column, and the reading says so and widens its interval.
"""
import numpy as np
from scipy import ndimage as ndi


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def frame(dark):
    H, W = dark.shape
    colsum, rowsum = dark.sum(axis=0), dark.sum(axis=1)
    cl = int(np.argmax(colsum[: W // 5]))
    cr = int(np.argmax(colsum[W * 4 // 5:])) + W * 4 // 5
    rt = int(np.argmax(rowsum[: H // 6]))
    rb = int(np.argmax(rowsum[H * 5 // 6:])) + H * 5 // 6

    def band(prof, i):
        lo = hi = i
        while prof[lo - 1] > 0.5 * prof[i]:
            lo -= 1
        while prof[hi + 1] > 0.5 * prof[i]:
            hi += 1
        return lo, hi

    return {"cl": band(colsum, cl), "cr": band(colsum, cr), "rt": band(rowsum, rt), "rb": band(rowsum, rb)}


def x_ticks(dark, fr, side):
    """Columns of the time ticks on the top or bottom frame line, from their inner stubs."""
    c0, c1 = fr["cl"][1] + 8, fr["cr"][0] - 8
    if side == "bottom":
        r0, r1 = fr["rb"][0] - 30, fr["rb"][0] - 6
        far = fr["rb"][0] - 70
    else:
        r0, r1 = fr["rt"][1] + 6, fr["rt"][1] + 30
        far = fr["rt"][1] + 70
    stub = dark[r0:r1, c0:c1].all(axis=0) & ~dark[far, c0:c1]
    return [float(np.mean(g)) + c0 for g in group(np.nonzero(stub)[0].tolist()) if 4 <= len(g) <= 30]


def y_ticks(dark, fr):
    """Rows of the current ticks on the left frame line (stub of 15-40 px inside, white beyond 80)."""
    c = fr["cl"][1]
    stub = dark[:, c + 4:c + 30].all(axis=1) & ~dark[:, c + 80] & ~dark[:, c + 60]
    rows = np.arange(dark.shape[0])
    ok = stub & (rows > fr["rt"][1] + 20) & (rows < fr["rb"][0] - 20)
    return [float(np.mean(g)) for g in group(np.nonzero(ok)[0].tolist()) if 4 <= len(g) <= 25]


def fit(px, val):
    a, b = np.polyfit(px, val, 1)
    return float(a), float(b), float(np.max(np.abs(np.polyval([a, b], px) - val)) / abs(a))


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    fr = frame(dark)
    xb, xt = x_ticks(dark, fr, "bottom"), x_ticks(dark, fr, "top")
    if len(xb) != 9 or len(xt) != 9:
        raise ValueError("expected 9 time ticks top and bottom, found %d and %d" % (len(xt), len(xb)))
    lab = np.arange(9) * 10.0
    bx = fit(np.array(xb), lab)
    tx = fit(np.array(xt), lab)
    yt = sorted(y_ticks(dark, fr))
    if len(yt) != 10:
        raise ValueError("expected 10 current ticks, found %d: %s" % (len(yt), yt))
    ya = fit(np.array(yt[:5]), np.array([5.0, 4, 3, 2, 1]))
    yb = fit(np.array(yt[5:]), np.array([-1.0, -2, -3, -4, -5]))
    lab_dark, n = ndi.label(dark)
    sizes = ndi.sum(dark, lab_dark, index=np.arange(1, n + 1))
    return {"dark": dark, "fr": fr, "bx": bx, "tx": tx, "ya": ya, "yb": yb, "yt": yt,
            "lab": lab_dark, "sizes": sizes, "rt": 0.5 * sum(fr["rt"]), "rb": 0.5 * sum(fr["rb"])}


def t_of(cal, col, row):
    """Time at a pixel: the top and bottom tick fits interpolated by row."""
    w = (row - cal["rt"]) / (cal["rb"] - cal["rt"])
    tt = cal["tx"][0] * col + cal["tx"][1]
    tb = cal["bx"][0] * col + cal["bx"][1]
    return (1 - w) * tt + w * tb


def col_of(cal, t, row):
    w = (row - cal["rt"]) / (cal["rb"] - cal["rt"])
    a = (1 - w) * cal["tx"][0] + w * cal["bx"][0]
    b = (1 - w) * cal["tx"][1] + w * cal["bx"][1]
    return (t - b) / a


def panel_rows(cal, panel):
    """Row range of a panel: A from the top frame to midway between the baselines; B below that."""
    ya, yb = cal["ya"], cal["yb"]
    zero_a = -ya[1] / ya[0]
    zero_b = -yb[1] / yb[0]
    mid = 0.5 * (zero_a + zero_b)
    if panel == "A":
        return int(cal["fr"]["rt"][1] + 40), int(mid)   # below the hanging time ticks
    return int(mid), int(cal["fr"]["rb"][0] - 40)


def solid_mask(cal, min_area=600):
    keep = np.zeros(cal["sizes"].size + 1, bool)
    keep[1:] = cal["sizes"] >= min_area
    return keep[cal["lab"]]


def dots(cal, panel, lo=150, hi=600, min_d=16):
    """Dot centres: what survives an opening with a disk of `min_d` px (wider than the 13 px traced
    line, narrower than the 18-21 px dots), round and of a single dot's area. Dots that touch the
    trace survive as part of a larger or elongated blob and are dropped."""
    yy, xx = np.mgrid[:min_d, :min_d]
    disk = (yy - min_d // 2) ** 2 + (xx - min_d // 2) ** 2 <= (min_d / 2) ** 2
    lab, n = ndi.label(ndi.binary_opening(cal["dark"], structure=disk))
    r0, r1 = panel_rows(cal, panel)
    c0, c1 = cal["fr"]["cl"][1] + 20, cal["fr"]["cr"][0] - 20
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if not lo <= rr.size < hi:
            continue
        r, c = float(rr.mean()), float(cc.mean())
        h, w = int(np.ptp(rr)) + 1, int(np.ptp(cc)) + 1
        if not (r0 + 30 <= r <= r1 and c0 <= c <= c1 and max(h, w) <= 1.3 * min(h, w)):
            continue
        # a lone dot: the dark pixels in a box 5 px wider than the blob are hardly more than the blob
        # (a piece of a letter, the trace's rounded peak or a dot touching the trace has more)
        box = cal["dark"][rr.min() - 5:rr.max() + 6, cc.min() - 5:cc.max() + 6]
        if box.sum() > 1.35 * rr.size:
            continue
        out.append((c, r, int(rr.size)))
    return out


def dot_pixels(cal, panel, grow=3):
    """Mask of the lone dots' own pixels, grown by `grow` px."""
    m = np.zeros_like(cal["dark"])
    H, W = m.shape
    yy, xx = np.mgrid[:H, :W]
    for c, r, area in dots(cal, panel):
        rad = np.sqrt(area / np.pi) + 2 + grow   # the opened blob is ~2 px inside the dot's edge
        r0, r1, c0, c1 = int(r - rad) - 1, int(r + rad) + 2, int(c - rad) - 1, int(c + rad) + 2
        m[r0:r1, c0:c1] |= (yy[r0:r1, c0:c1] - r) ** 2 + (xx[r0:r1, c0:c1] - c) ** 2 <= rad ** 2
    return m


def y_of(cal, panel, row):
    a, b, _ = cal["ya"] if panel == "A" else cal["yb"]
    return a * row + b


def _dt_err(cal):
    """Time uncertainty of a point (usec): 3 px centring plus the larger time-tick misfit."""
    a = abs(cal["bx"][0])
    return a * (3.0 + max(cal["bx"][2], cal["tx"][2]))


def _run_at(mask, col, r0, r1, near=None, panel="A"):
    """The trace's dark run in a column: the lowest run in panel A (the panel letter and the dotted
    curve's outliers lie above the trace there), the highest in panel B; or the run nearest `near`."""
    col_px = mask[r0:r1, int(round(col))]
    runs = [(g[0] + r0, g[-1] + r0) for g in group(np.nonzero(col_px)[0].tolist())]
    if not runs:
        return None
    if near is None:
        return max(runs) if panel == "A" else min(runs)
    return min(runs, key=lambda q: abs(0.5 * (q[0] + q[1]) - near))


def read_trace(image, at, panel):
    """The solid trace of a panel at the times in `at` (usec)."""
    cal = calibrate(image)
    mask = solid_mask(cal)
    r0, r1 = panel_rows(cal, panel)
    a, b, mis = cal["ya"] if panel == "A" else cal["yb"]
    zero = -b / a
    # isolated dots of the dotted curve, slightly dilated, are taken out of the trace mask
    mask = cal["dark"] & ~dot_pixels(cal, panel)
    found = []
    for t in at:
        t = float(t)
        col = col_of(cal, t, zero)
        run = _run_at(mask, col, r0, r1, panel=panel)
        if run is None or col <= cal["fr"]["cl"][1] + 3 or col >= cal["fr"]["cr"][0] - 3:
            found.append((t, col, None))
            continue
        found.append((t, col, run))
    # the drawn line's own thickness: the thinnest vertical run among the columns read
    width = float(min(q[2][1] - q[2][0] + 1 for q in found if q[2] is not None))
    out = []
    dt = _dt_err(cal)
    for t, col, run in found:
        if run is None:
            out.append({"x": t, "y": None, "note": "no trace found in this column (frame or gap)"})
            continue
        row = 0.5 * (run[0] + run[1])
        thick = run[1] - run[0] + 1
        # local slope from the trace 15 px either side, for the time uncertainty and the expected
        # vertical thickness of a sloping line
        rl = _run_at(mask, col - 15, r0, r1, near=row)
        rr = _run_at(mask, col + 15, r0, r1, near=row)
        slope, dr = 0.0, 0.0
        if rl is not None and rr is not None:
            dr = 0.5 * (rr[0] + rr[1]) - 0.5 * (rl[0] + rl[1])
            slope = abs(y_of(cal, panel, 0.5 * (rr[0] + rr[1])) - y_of(cal, panel, 0.5 * (rl[0] + rl[1]))) / (30 * abs(cal["bx"][0]))
        expected = width * float(np.sqrt(1 + (dr / 30.0) ** 2))
        dpx = 3.0 + mis
        note = "solid trace; %.0f px vertical run (line %.0f px), interval: 3 px centring plus %.1f px tick misfit" % (thick, width, mis)
        if thick > 1.4 * expected:
            dpx += 0.5 * (thick - expected)
            note += ", widened by half the excess thickness (a dot merges with the line here)"
        dy = abs(a) * dpx + slope * dt
        if slope * dt > 0.001:
            note += ", plus slope x time uncertainty (%.2f usec)" % dt
        y = y_of(cal, panel, row)
        out.append({"x": t, "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(col), float(row)], "px_lo": float(row + dy / abs(a)),
                    "px_hi": float(row - dy / abs(a)), "note": note})
    return out


def read_dots(image, panel, min_area=150):
    """Every isolated dot of a panel's dotted curve, at its own time."""
    cal = calibrate(image)
    a, b, mis = cal["ya"] if panel == "A" else cal["yb"]
    pts = sorted(dots(cal, panel))
    data = [(t_of(cal, c, r), y_of(cal, panel, r), c, r) for c, r, _ in pts]
    dt = _dt_err(cal)
    out = []
    for i, (t, y, c, r) in enumerate(data):
        nb = [data[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(data)]
        slope = max([abs((q[1] - y) / (q[0] - t)) for q in nb if abs(q[0] - t) > 0.05] or [0.0])
        dpx = 3.0 + mis
        dy = abs(a) * dpx + slope * dt
        out.append({"x": round(float(t), 3), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(r)], "px_lo": float(r + dy / abs(a)), "px_hi": float(r - dy / abs(a)),
                    "note": "dot centroid; interval: 3 px centring plus %.1f px tick misfit plus the steeper "
                            "neighbour slope (%.2f per usec) times %.2f usec time uncertainty" % (mis, slope, dt)})
    return out
