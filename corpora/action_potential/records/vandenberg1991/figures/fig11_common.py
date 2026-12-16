"""Shared axis calibration for Fig. 11 (p. 16): frame, x ticks at -140..-80 mV, y ticks every 1 ms."""
import numpy as np


def dark(image):
    g = image.astype(float).mean(axis=2)
    return g < 128


def frame(mask):
    """Rows and columns of the plot frame: the longest dark lines."""
    h, w = mask.shape
    cols = mask.sum(axis=0)
    rows = mask.sum(axis=1)
    left = int(np.argmax(cols[: w // 2]))
    right = w // 2 + int(np.argmax(cols[w // 2:]))
    top = int(np.argmax(rows[: h // 2]))
    bottom = h // 2 + int(np.argmax(rows[h // 2:]))
    return left, right, top, bottom


def _centers(flags, offset=0):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append(offset + (start + i - 1) / 2.0)
            start = None
    return out


def calibrate(image):
    m = dark(image)
    left, right, top, bottom = frame(m)
    # inner and outer edges of each frame line, taken where no tick or curve touches it
    # (the narrowest dark run across the frame over many rows or columns)
    def _edge(line, pos, step):
        k = pos
        while 0 < k + step < len(line) and line[k + step]:
            k += step
        return k

    cs = range(left + 100, right - 100, 7)
    bis = [_edge(m[:, c], bottom, -1) for c in cs if m[bottom, c]]
    bos = [_edge(m[:, c], bottom, 1) for c in cs if m[bottom, c]]
    bi, bo = max(bis), min(bos)
    rs = range(top + 100, bottom - 100, 7)
    ri = max(_edge(m[r, :], right, -1) for r in rs if m[r, right])
    li = min(_edge(m[r, :], left, 1) for r in rs if m[r, left])
    lo_ = max(_edge(m[r, :], left, -1) for r in rs if m[r, left])
    th = bo - bi + 1
    # x ticks: short vertical strokes standing up from the bottom frame
    band = m[bi - 25: bi - 5, :]
    xt = _centers(band.sum(axis=0) >= band.shape[0] - 1)
    xt = [c for c in xt if li + 60 < c < ri - 60]
    # the four interior major ticks are -140, -120, -100, -80; the left frame is -160
    xs = [(lo_ + li) / 2.0] + xt
    xv = [-160.0, -140.0, -120.0, -100.0, -80.0][: len(xs)]
    px = np.polyfit(xs, xv, 1)
    x_mis = float(np.max(np.abs(np.polyval(px, xs) - xv)))
    # y ticks: short strokes pointing left from the right frame
    bandy = m[:, ri - 12: ri - 3]
    yt = _centers(bandy.sum(axis=1) >= bandy.shape[1] - 1)
    yt = [c for c in yt if top + 80 < c < bi - 30]
    # long (major) ticks: strokes still dark further from the frame
    longb = m[:, ri - 40: ri - 25]
    major = [c for c in yt if longb[int(round(c))].sum() >= longb.shape[1] - 1]
    # majors from top: 10 then 5; the bottom frame is 0
    major = sorted(major)
    ys = [major[0], major[1], (bi + bo) / 2.0]
    yv = [10.0, 5.0, 0.0]
    p0 = np.polyfit(ys, yv, 1)
    # every tick is a whole ms: refit with all of them
    allv = [round(float(np.polyval(p0, c))) for c in yt]
    ys2 = ys + yt
    yv2 = yv + allv
    py = np.polyfit(ys2, yv2, 1)
    y_mis = float(np.max(np.abs(np.polyval(py, ys2) - yv2)))
    return {"m": m, "box": (left, right, top, bottom), "th": th, "px": px, "py": py,
            "x_mis": x_mis, "y_mis": y_mis}


def col_of(cal, x):
    a, b = cal["px"]
    return (x - b) / a


def y_of(cal, row):
    return float(np.polyval(cal["py"], row))
