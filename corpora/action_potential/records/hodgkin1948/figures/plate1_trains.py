"""Plate 1: the time of every impulse in each of the six photographed records, after the make of
the current in that record.

The plate is printed sideways: time runs up the page, and the time scale (0, 1, 2, 3 sec.) is the
vertical line at the right. Each record is a thick vertical trace; an impulse is a long thin line
across it, and the make and break of the current show as a sideways step of the trace with a
short artefact line. The records are told apart by their order from the left, which is the order
of the labels printed at their tops (1.00, 1.06, 1.23, 1.37, 1.65, 2.20: current relative to
rheobase).

Everything is found in the image:
  - seconds per pixel from the four ticks of the time scale;
  - each trace's centre, row by row;
  - impulses as lines that are dark on both sides of the trace, further out than the artefacts
    reach; the lines are not square to the trace, so each is carried along its own slope to the
    centre of the trace;
  - the make as the row where the trace leaves its resting line.
A point is {x: the record's label, y: time after make in seconds}.
"""
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import find_peaks

LABELS = [1.00, 1.06, 1.23, 1.37, 1.65, 2.20]   # printed at the top of the records, left to right
SCALE_LABELS = [0.0, 1.0, 2.0, 3.0]             # printed beside the ticks of the time scale, bottom to top
BAND = (160, 215)      # px from the trace centre: beyond the artefact lines, inside the impulse lines
INNER = (150, 180)     # two sub-bands of one side, for the slope of the lines
OUTER = (195, 225)
GREY = (270, 310)      # px from the trace centre: beyond the ends of the impulse lines
HEIGHT = 0.07          # least darkness of a line above the grey of the photograph (0 white .. 1 black)
FAINT = 0.12           # below this a line is called faint in its note
MAKE_SHIFT = -13.0     # px from the row where the trace is found to have left its resting line to the make
MAKE_HALF = 15.0       # px, how well the make is located


def _runs(mask):
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return []
    return [(int(r[0]), int(r[-1])) for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)]


def time_scale(g):
    """Row of each tick of the scale -> (rows, seconds per px, misfit in px, column of the line)."""
    H, W = g.shape
    right = g[:, int(0.85 * W):]
    cols = _runs((right < 100).mean(0) > 0.5)
    c0, c1 = max(cols, key=lambda r: r[1] - r[0])
    line = int(0.85 * W) + (c0 + c1) / 2.0
    strip = g[:, int(line) - 95:int(line) - 20]
    ticks = [(a + b) / 2.0 for a, b in _runs((strip < 110).mean(1) > 0.5)]
    if len(ticks) != len(SCALE_LABELS):
        raise ValueError("time scale: found %d ticks, expected %d" % (len(ticks), len(SCALE_LABELS)))
    rows = np.array(sorted(ticks, reverse=True))          # bottom tick first: 0 sec
    t = np.array(SCALE_LABELS)
    slope, icpt = np.polyfit(t, rows, 1)                  # rows per second (negative: time runs up)
    resid = rows - (icpt + slope * t)
    return rows, -1.0 / slope, float(np.abs(resid).max()), float(np.sqrt((resid ** 2).mean())), line


def trace_centres(g, line):
    """Centre column of each trace at every row, tracked up from the bottom of the plate."""
    H, W = g.shape
    base = g[int(0.92 * H):int(0.97 * H), :int(line) - 150]
    starts = [(a + b) / 2.0 for a, b in _runs((base < 90).mean(0) > 0.5) if b - a > 30]
    out = []
    for c0 in starts:
        c = np.full(H, np.nan)
        recent = [c0] * 15
        for r in range(H - 1, -1, -1):
            cur = float(np.median(recent))
            lo = int(round(cur)) - 90
            seg = g[r, max(lo, 0):lo + 181]
            dark = np.where(seg < 90)[0]
            if len(dark) >= 20:
                # the longest dark run nearest the previous centre is the trace
                val = max(lo, 0) + float(np.median(dark))
                if abs(val - cur) < 25:
                    recent = recent[1:] + [val]
            c[r] = float(np.median(recent))
        out.append(median_filter(c, size=15, mode="nearest"))
    return out


def band_profile(dk, c, d0, d1, side):
    """Mean darkness at each row over the columns d0..d1 px to one side of the centre."""
    H, W = dk.shape
    rows = np.arange(H)
    acc = np.zeros(H)
    n = 0
    for d in range(d0, d1 + 1, 3):
        cols = np.clip(np.round(c + side * d).astype(int), 0, W - 1)
        acc += dk[rows, cols]
        n += 1
    return acc / n


def _lag(a, b, lags):
    """The shift of b against a (in rows) that matches them best."""
    a = a - a.mean()
    b = b - b.mean()
    best, score = 0.0, -np.inf
    m = int(np.ceil(np.abs(lags).max())) + 1
    x = np.arange(len(a))
    for lag in lags:
        s = float((a[m:-m] * np.interp(x[m:-m] + lag, x, b)).sum())
        if s > score:
            best, score = float(lag), s
    return best


def read_record(dk, c, sec_per_px):
    """Impulse rows (at the trace centre) and the make row of one record."""
    H = dk.shape[0]
    dm = (BAND[0] + BAND[1]) / 2.0
    L = band_profile(dk, c, BAND[0], BAND[1], -1)
    R = band_profile(dk, c, BAND[0], BAND[1], +1)
    # slope of the lines: the shift of the right side against the left that matches them best, with
    # the grey of the photograph taken off so that only the lines count
    Lp = np.clip(L - median_filter(L, size=61, mode="nearest"), 0, None)
    Rp = np.clip(R - median_filter(R, size=61, mode="nearest"), 0, None)
    lag = _lag(Lp, Rp, np.arange(-32, 12.01, 0.25))   # R(r + lag) matches L(r)
    slope = lag / (2 * dm)
    # an impulse is a whole line: dark in every part of the band on both sides (a speck, a printed
    # label or the end of an artefact darkens only some), each part carried along the slope to the centre
    x = np.arange(H, dtype=float)
    edges = np.linspace(BAND[0], BAND[1], 4).round().astype(int)
    parts = []
    for side in (-1, +1):
        for d0, d1 in zip(edges[:-1], edges[1:]):
            prof = band_profile(dk, c, int(d0), int(d1), side)
            parts.append(np.interp(x + slope * side * (d0 + d1) / 2.0, x, prof))
    C = uniform_filter1d(np.min(parts, axis=0), 3)
    # a line stands above the grey of the photograph (whose halftone gives ripples of up to 0.075 in
    # prominence, never more than 0.03 above the grey) and above the gaps beside it
    # the grey at each row: the same strip of photograph further out, beyond the ends of the lines
    grey = np.minimum(band_profile(dk, c, GREY[0], GREY[1], -1), band_profile(dk, c, GREY[0], GREY[1], +1))
    grey = uniform_filter1d(median_filter(grey, size=101, mode="nearest"), 51)
    peaks, props = find_peaks(C, prominence=0.03, distance=7)
    rows = []
    for p in peaks:
        if C[p] - grey[p] < HEIGHT:
            continue
        a, b = max(p - 4, 0), min(p + 5, H)
        w = C[a:b] - C[a:b].min()
        rows.append((float((np.arange(a, b) * w).sum() / w.sum()), float(C[p] - grey[p])))
    rows.sort(reverse=True)                           # first impulse (lowest on the page) first
    dark = np.array([d for _, d in rows])
    rows = np.array([r for r, _ in rows])
    # make: going up from the bottom, the first row where the centre has left its resting line for good
    make = None
    below = np.arange(30, 330)
    for r in range(H - 340, 30, -1):
        k, c0 = np.polyfit(below, c[r + 30:r + 330], 1)   # the resting line just below, carried up to this row
        if np.all(np.abs(c[r - 20:r + 1] - (c0 + k * np.arange(-20, 1))) > 4.0):
            make = float(r)
            break
    return rows, make, slope, C, dark


def read(image, at):
    g = np.asarray(image, dtype=float)
    if g.ndim == 3:
        g = g[:, :, :3].mean(2)
    dk = (255.0 - g) / 255.0
    tick_rows, sec_per_px, max_res, rms_res, line = time_scale(g)
    centres = trace_centres(g, line)
    if len(centres) != len(LABELS):
        raise ValueError("found %d traces, expected %d" % (len(centres), len(LABELS)))
    out = []
    for label, c in zip(LABELS, centres):
        rows, make, slope, _, dark = read_record(dk, c, sec_per_px)
        if make is None:
            out.append({"x": label, "y": None, "note": "make of the current not found in record %.2f" % label})
            continue
        # The make artefact (a short line at the corner of the trace) lies 5 to 27 px above the row
        # found, where the centre has already moved by 4 px: the make is taken 13 px above it, +/- 15 px.
        make_c, make_half = make + MAKE_SHIFT, MAKE_HALF
        keep = rows < make_c - make_half               # impulses follow the make; nearer, a line may be its artefact
        rows, dark = rows[keep], dark[keep]
        for i, (r, d) in enumerate(zip(rows, dark), start=1):
            t = (make_c - r) * sec_per_px
            # 95 %: the impulse line (one pixel of the scan is 4 px here), the make, and the scale's misfit
            half = (np.hypot(4.0, make_half) + max_res * (make_c - r) / abs(tick_rows[0] - tick_rows[-1])) * sec_per_px
            col = float(c[int(round(r))])
            out.append({"x": label, "y": float(t), "lo": float(t - half), "hi": float(t + half),
                        "px": [col, float(r)], "px_lo": float(r - 4), "px_hi": float(r + 4),
                        "note": "record %.2f, impulse %d%s; make at row %.0f +/- %.0f; scale %.4f ms/px, misfit max %.1f px"
                                % (label, i, " (faint line)" if d < FAINT else "", make_c, make_half,
                                   1000 * sec_per_px, max_res)})
    return out
