"""Shared helpers for the figure readings of clay1986. Everything is measured on the rendered crop (1200 dpi).
The page is a 1-bit scan at 300 dpi, so one scanned pixel is 4 pixels of the crop: NATIVE.
Typed numbers are the axis or scale-bar labels, the windows in which ticks are looked for, and seed
positions that say which marker or line is meant.
"""
import numpy as np

NATIVE = 4.0


def ink(image):
    return np.asarray(image).astype(float).mean(axis=2) < 128


def runs(v):
    """[start, end] of each run of True."""
    v = np.concatenate([[False], np.asarray(v, bool), [False]]).astype(int)
    d = np.diff(v)
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def nearest_run(v, near):
    rs = runs(v)
    return min(rs, key=lambda r: abs((r[0] + r[1]) / 2 - near)) if rs else None


class Line:
    """value = a + b * pixel, least squares through (pixel, label) pairs; `misfit` in pixels, at least half a
    scanned pixel."""

    def __init__(self, marks):
        p, v = np.array(marks, float).T
        self.b, self.a = np.polyfit(p, v, 1)
        self.misfit = max(NATIVE / 2, float(np.abs((v - self.a) / self.b - p).max()))

    def value(self, p):
        return self.a + self.b * p

    def pixel(self, v):
        return (v - self.a) / self.b


def ticks_y(m, cols, near):
    """Centre row of the tick nearest each expected row, in a band of columns beside the axis."""
    band = m[:, cols[0]:cols[1]].all(axis=1)
    out = []
    for r in near:
        a, b = nearest_run(band, r)
        assert abs((a + b) / 2 - r) < 25, f"tick not found near row {r}"
        out.append((a + b) / 2)
    return out


def ticks_x(m, rows, near):
    band = m[rows[0]:rows[1], :].all(axis=0)
    out = []
    for c in near:
        a, b = nearest_run(band, c)
        assert abs((a + b) / 2 - c) < 25, f"tick not found near column {c}"
        out.append((a + b) / 2)
    return out


def follow(m, seeds, half=10, reach=45):
    """Follow a thin, possibly dotted, line whose course is given roughly by `seeds` [(column, row), ...].
    Returns f(column) -> (row, half-spread) from the ink within `half` columns and `reach` rows of the course,
    after removing the course's slope over those columns."""
    sc, sr = np.array(seeds, float).T

    def at(c, course=None):
        c0, c1 = int(round(c - half)), int(round(c + half)) + 1
        mid = np.interp(c, sc, sr)
        slope = (np.interp(c + 60, sc, sr) - np.interp(c - 60, sc, sr)) / (min(c + 60, sc[-1]) - max(c - 60, sc[0]))
        rr, cc = np.where(m[:, c0:c1])
        d = rr - (mid + slope * (cc + c0 - c))
        for r in (reach, reach / 2):
            keep = np.abs(d - (0 if r == reach else np.median(d[np.abs(d) <= reach]))) <= r
            dd = d[keep]
        if len(dd) < 16:
            return None
        return mid + float(dd.mean()), float(np.percentile(dd, 90) - np.percentile(dd, 10)) / 2

    return at
