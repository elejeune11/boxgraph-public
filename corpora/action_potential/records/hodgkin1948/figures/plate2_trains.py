"""Plate 2: the time of every impulse in each of the six photographed records, after the make of
the current in that record.

The plate is printed sideways, like Plate 1: time runs up the page, and the time scale (0, 1, 2,
3 sec.) is the vertical line at the right. Each record is a thick vertical trace; an impulse is a
long thin line across it, and the make and break of the current show as a sideways step of the
trace with a short artefact line. The records are told apart by their order from the left, which
is the order of the labels printed at their feet (1.00, 1.05, 1.55, 1.78, 2.70, 4.54: current
relative to rheobase).

Everything is found in the image:
  - seconds per pixel from the four ticks of the time scale;
  - each trace's centre, row by row;
  - impulses as lines that are dark on both sides of the trace, further out than the artefacts
    reach; the lines are not square to the trace, so each is carried along its own slope to the
    centre of the trace;
  - the make as the row where the trace leaves its resting line.
A point is {x: the record's label, y: time after make in seconds}.

The method is that of plate1_trains.py, written out again here because the lines of this plate
are shorter and closer (down to 6 pixels of the scan apart), and its time scale is found
differently (its line is not straight).
"""
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import find_peaks

LABELS = [1.00, 1.05, 1.55, 1.78, 2.70, 4.54]   # printed at the foot of the records, left to right
SCALE_LABELS = [0.0, 1.0, 2.0, 3.0]             # printed beside the ticks of the time scale, bottom to top
BAND = (80, 165)       # px from the trace centre: beyond the artefact lines, inside the impulse lines
PROMINENCE = 0.075     # least darkness of a line above the gaps beside it (0 white .. 1 black)
FAINT = 0.12           # below this a line is called faint in its note
LINE_HALF = 6.0        # px, how well the middle of a line is found (a pixel of the scan is 4 px)
DARK = 0.65            # darkness of the trace and of the make artefact (0 white .. 1 black)
WIDER = 14.0           # px by which the make artefact widens the dark of the trace, at least
MAKE_SHIFT = -8.0      # px from the lowest row of the make artefact to its middle (it is about 4 pixels of the scan thick)
MAKE_HALF = 12.0       # px, how well the make is located


def _runs(mask):
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return []
    return [(int(r[0]), int(r[-1])) for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)]


def time_scale(g):
    """Row of each tick of the scale -> (rows, seconds per px, max misfit, rms misfit, column of the line)."""
    H, W = g.shape
    x0 = int(0.90 * W)
    right = g[:, x0:]
    frac = uniform_filter1d((right < 110).mean(0), 25)   # the line wanders by some px: a band of columns
    line0 = x0 + int(np.argmax(frac))
    # the line at each row: the darkest columns near it
    line = np.full(H, float(line0))
    for r in range(H):
        seg = g[r, line0 - 30:line0 + 31]
        dark = np.where(seg < 110)[0]
        if len(dark):
            line[r] = line0 - 30 + float(np.median(dark))
    line = median_filter(line, size=41, mode="nearest")
    # a tick is a short line to the left of the scale line
    rows_i = np.arange(H)
    acc = np.zeros(H)
    n = 0
    for d in range(25, 61, 3):
        acc += g[rows_i, np.round(line - d).astype(int)] < 120
        n += 1
    ticks = [(a + b) / 2.0 for a, b in _runs(acc / n > 0.6) if b - a >= 4]
    if len(ticks) != len(SCALE_LABELS):
        raise ValueError("time scale: found %d ticks, expected %d: %s" % (len(ticks), len(SCALE_LABELS), ticks))
    rows = np.array(sorted(ticks, reverse=True))          # bottom tick first: 0 sec
    t = np.array(SCALE_LABELS)
    slope, icpt = np.polyfit(t, rows, 1)                  # rows per second (negative: time runs up)
    resid = rows - (icpt + slope * t)
    return rows, -1.0 / slope, float(np.abs(resid).max()), float(np.sqrt((resid ** 2).mean())), float(line0)


def trace_centres(g, line, bottom):
    """Centre column of each trace at every row, tracked up from the foot of the plate."""
    H, W = g.shape
    base = g[int(bottom) - 80:int(bottom) - 40, :int(line) - 150]   # a short strip: the traces are not upright
    starts = [(a + b) / 2.0 for a, b in _runs((base < 90).mean(0) > 0.5) if b - a >= 10]   # the thinnest trace is 4 pixels of the scan
    out = []
    for c0 in starts:
        c = np.full(H, c0)
        recent = [c0] * 15
        for r in range(int(bottom) - 40, -1, -1):
            cur = float(np.median(recent))
            lo = int(round(cur)) - 90
            seg = g[r, max(lo, 0):lo + 181]
            dark = np.where(seg < 90)[0]
            if len(dark) >= 10:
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


def read_record(dk, c, bottom, top=0.0):
    """Impulse rows (at the trace centre) and the make row of one record."""
    H = dk.shape[0]
    dm = (BAND[0] + BAND[1]) / 2.0
    L = band_profile(dk, c, BAND[0], BAND[1], -1)
    R = band_profile(dk, c, BAND[0], BAND[1], +1)
    # slope of the lines: the shift of the right side against the left that matches them best, with
    # the grey of the photograph taken off so that only the lines count. The search is kept below the
    # closest spacing of the lines, so that a line is not matched with its neighbour.
    Lp = np.clip(L - median_filter(L, size=61, mode="nearest"), 0, None)
    Rp = np.clip(R - median_filter(R, size=61, mode="nearest"), 0, None)
    lag = _lag(Lp, Rp, np.arange(-11, 11.01, 0.25))   # R(r + lag) matches L(r)
    slope = lag / (2 * dm)
    # an impulse is a line on both sides of the trace: the darkness of the band on each side, carried
    # along the slope to the centre, and the lesser of the two (a speck or a printed label darkens one
    # side only). The band is averaged over its 85 px and over 7 rows, which leaves the halftone of the
    # photograph with a prominence of 0.05 at most; the faintest line stands 0.10 above its surroundings.
    x = np.arange(H, dtype=float)
    Ls = np.interp(x - slope * dm, x, L)
    Rs = np.interp(x + slope * dm, x, R)
    C = uniform_filter1d(np.minimum(Ls, Rs), 7)
    peaks, props = find_peaks(C, prominence=PROMINENCE, distance=13)   # the closest lines are about 22 px apart
    rows = []
    for p, q in zip(peaks, props["prominences"]):
        if p > bottom - 30 or p < top + 30:           # the edges of the photograph
            continue
        a, b = max(p - 6, 0), min(p + 7, H)
        w = C[a:b] - C[a:b].min()
        rows.append((float((np.arange(a, b) * w).sum() / w.sum()), float(q)))
    rows.sort(reverse=True)                           # first impulse (lowest on the page) first
    dark = np.array([d for _, d in rows])
    rows = np.array([r for r, _ in rows])
    # make: its artefact is a short line across the trace. Going up from the foot, it is the first place
    # where the dark of the trace is wider than the resting trace below it (the traces drift sideways
    # before the make, so the position of the centre does not show it).
    W = dk.shape[1]
    width = np.zeros(H)
    for r in range(H):
        a = int(round(c[r]))
        width[r] = float((dk[r, max(a - 90, 0):min(a + 91, W)] > DARK).sum())
    make = None
    for r in range(int(bottom) - 260, 30, -1):
        rest = float(np.median(width[r + 20:r + 220]))
        if np.all(width[r - 7:r + 1] > rest + WIDER):
            make = float(r)
            break
    return rows, make, slope, C, dark


def read(image, at):
    g = np.asarray(image, dtype=float)
    if g.ndim == 3:
        g = g[:, :, :3].mean(2)
    dk = (255.0 - g) / 255.0
    tick_rows, sec_per_px, max_res, rms_res, line = time_scale(g)
    # the foot of the photograph: the last row where the strip of the plate is grey, not white paper
    mid = g[:, int(0.1 * g.shape[1]):int(0.8 * g.shape[1])].mean(1)
    grey_rows = np.where(uniform_filter1d(mid, 9) < 225)[0]
    bottom, top = float(grey_rows.max()), float(grey_rows.min())
    centres = trace_centres(g, line, bottom)
    if len(centres) != len(LABELS):
        raise ValueError("found %d traces, expected %d" % (len(centres), len(LABELS)))
    out = []
    for label, c in zip(LABELS, centres):
        rows, make, slope, _, dark = read_record(dk, c, bottom, top)
        if make is None:
            out.append({"x": label, "y": None, "note": "make of the current not found in record %.2f" % label})
            continue
        make_c, make_half = make + MAKE_SHIFT, MAKE_HALF
        keep = rows < make_c - make_half               # impulses follow the make; nearer, a line may be its artefact
        rows, dark = rows[keep], dark[keep]
        for i, (r, d) in enumerate(zip(rows, dark), start=1):
            t = (make_c - r) * sec_per_px
            # 95 %: the impulse line, the make, and the scale's misfit (which grows with the time read)
            half = (np.hypot(LINE_HALF, make_half) + max_res * (make_c - r) / abs(tick_rows[0] - tick_rows[-1])) * sec_per_px
            col = float(c[int(round(r))])
            out.append({"x": label, "y": float(t), "lo": float(t - half), "hi": float(t + half),
                        "px": [col, float(r)], "px_lo": float(r - LINE_HALF), "px_hi": float(r + LINE_HALF),
                        "note": "record %.2f, impulse %d%s; make at row %.0f +/- %.0f; scale %.4f ms/px, misfit max %.1f px"
                                % (label, i, " (faint line)" if d < FAINT else "", make_c, make_half,
                                   1000 * sec_per_px, max_res)})
    return out
