"""Shared calibration helpers for the figure readings of prinz2003 (scanned halftone figures).

Frame. The plot frame of a panel is found from the image: the axis lines are the rows and columns
whose longest dark run (gray value below `dark`) covers most of the panel. Each axis line is a band
of a few pixels; its centre and its inner and outer edges are returned.

Ticks. Along an axis line, a tick is a group of neighbouring columns (rows) where a dark run of
length `lmin`..`lmax` leaves the line on the given side, no wider than `wmax` pixels. Ticks are
split into major and minor by length (major: at least 75% of the longest). The major ticks are
matched in order to the printed tick labels that the caller gives (read off the figure) and the
axis is fitted by least squares; the misfit is the largest residual at the ticks, in pixels.
With axis_from_all, majors and minors together are taken as the largest subset of tick positions
on one evenly spaced sequence (within 8% of the spacing or 3 px: scanned ticks alternate by a pixel
or two); a tick hidden under a marker is skipped, a mark off the sequence is dropped, and the
majors in the sequence carry the printed labels in order.
"""
import numpy as np


def gray(image):
    return image[..., :3].astype(float).mean(axis=2)


def longest_run(v, gap=2):
    best, bs, be = 0, 0, 0
    start, last = None, None
    for i, x in enumerate(list(v) + [False] * (gap + 2)):
        if x:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            if last + 1 - start > best:
                best, bs, be = last + 1 - start, start, last + 1
            start = None
    return best, bs, be


def lines(d, axis, frac):
    """Indices of rows (axis=0) or columns (axis=1) whose longest dark run is at least frac of the
    image extent, grouped into bands: list of (first, last, run_start, run_end)."""
    n = d.shape[0] if axis == 0 else d.shape[1]
    ext = d.shape[1] if axis == 0 else d.shape[0]
    hits = []
    for i in range(n):
        v = d[i] if axis == 0 else d[:, i]
        L, s, e = longest_run(v)
        if L >= frac * ext:
            hits.append((i, s, e))
    bands = []
    for i, s, e in hits:
        if bands and i - bands[-1][1] <= 1:
            b = bands[-1]
            bands[-1] = (b[0], i, min(b[2], s), max(b[3], e))
        else:
            bands.append((i, i, s, e))
    return bands


def ticks(d, line_first, line_last, span, side, orient, lmin=8, lmax=80, wmax=12):
    """Ticks on an axis band [line_first, line_last]. orient 'h' for a horizontal axis (ticks are
    columns), 'v' for a vertical one (ticks are rows). side +1: ticks leave towards larger index
    (below a horizontal axis / right of a vertical one), -1: towards smaller. Returns
    [(centre, length, width)]."""
    a, b = span
    lens = {}
    for p in range(int(a), int(b)):
        k = (line_last + 1) if side > 0 else (line_first - 1)
        lim = d.shape[0] if orient == "h" else d.shape[1]
        for _ in range(3):  # a light pixel or two at the edge of the axis line
            if 0 <= k < lim and not (d[k, p] if orient == "h" else d[p, k]):
                k += side
        n = 0
        while 0 <= k < lim:
            px = d[k, p] if orient == "h" else d[p, k]
            if not px:
                break
            n += 1
            k += side
        lens[p] = n
    out, cur = [], []
    for p in sorted(lens) + [None]:
        ok = p is not None and lmin <= lens[p] <= lmax
        if ok and (not cur or p == cur[-1] + 1):
            cur.append(p)
            continue
        if cur and len(cur) <= wmax:
            out.append(((cur[0] + cur[-1]) / 2 + 0.5, max(lens[q] for q in cur), len(cur)))
        cur = [p] if ok else []
    return out


def regular(pos, n, tol=0.08):
    """The n positions among pos that best form an evenly spaced sequence (a tick hidden under a
    curve may be missing: then the sequence is completed by its spacing is not attempted; the caller
    gets fewer than n and must match labels accordingly). Returns the evenly spaced subset with the
    most members (up to n)."""
    pos = sorted(pos)
    best = []
    for i in range(len(pos)):
        for j in range(i + 1, len(pos)):
            for k in range(1, min(n, 4)):
                step = (pos[j] - pos[i]) / k
                if step < 5:
                    continue
                mem = [(m, p) for p in pos for m in [round((p - pos[i]) / step)]
                       if 0 <= m < n and abs(p - pos[i] - m * step) <= max(3.0, tol * step)]
                idx = {}
                for m, p in mem:
                    if m not in idx or abs(p - pos[i] - m * step) < abs(idx[m] - pos[i] - m * step):
                        idx[m] = p
                if len(idx) > len(best):
                    best = sorted(idx.items())
    return best


class Axis:
    def __init__(self, pairs, scale="linear"):
        """pairs: [(pixel, value)]; value = a + b * pixel (in log10 for a log axis)."""
        self.scale = scale
        p = np.array([q for q, _ in pairs], float)
        v = np.array([w for _, w in pairs], float)
        if scale == "log10":
            v = np.log10(v)
        self.b, self.a = np.polyfit(p, v, 1)
        self.misfit = float(np.max(np.abs(p - (v - self.a) / self.b))) if len(p) > 2 else 0.0
        self.misfit = max(self.misfit, 0.5)

    def val(self, px):
        u = self.a + self.b * px
        return 10 ** u if self.scale == "log10" else u

    def pix(self, v):
        u = np.log10(v) if self.scale == "log10" else v
        return (u - self.a) / self.b

    def per_px(self):
        return abs(self.b)


def axis_from_all(found, major_values, step, scale="linear", major_frac=0.75, n_max=60):
    """All ticks (major and minor) form one evenly spaced sequence of value step `step`; the major
    ticks among them (by length) are matched in order to the printed `major_values`, which fixes
    the value of every tick. Returns the fitted Axis and the pairs (pixel, value)."""
    longest = max(L for _, L, _ in found)
    sub = regular([c for c, _, _ in found], n_max)
    lens = {c: L for c, L, _ in found}
    majors = [(m, p) for m, p in sub if lens[p] >= major_frac * longest]
    if not majors:
        raise ValueError("no major ticks in the regular sequence")
    m0, _ = majors[0]
    v0 = major_values[0]
    pairs = [(p, v0 + (m - m0) * step) for m, p in sub]
    # the majors must carry their printed values
    for (m, p), v in zip(majors, major_values):
        if abs(v0 + (m - m0) * step - v) > 1e-9 * max(1, abs(v)):
            raise ValueError(f"major tick at {p} does not match label {v}")
    lo, hi = min(major_values), max(major_values)
    pairs = [(p, v) for p, v in pairs if lo - 1e-9 <= v <= hi + 1e-9] if len(major_values) > 1 else pairs
    return Axis(pairs, scale), pairs


def axis_from_ticks(found, labels, scale="linear", major_frac=0.75):
    """Match the major ticks among `found` (from ticks()) to the evenly spaced printed `labels`.
    The evenly spaced subset of the major ticks is indexed 0..len(labels)-1; a missing tick is
    skipped. Returns the fitted Axis and the matched pairs."""
    if not found:
        raise ValueError("no ticks found")
    longest = max(L for _, L, _ in found)
    major = [c for c, L, _ in found if L >= major_frac * longest]
    sub = regular(major, len(labels))
    if len(sub) < 2:
        raise ValueError("fewer than 2 regular major ticks")
    m0 = sub[0][0]
    pairs = [(p, labels[m - m0]) for m, p in sub if 0 <= m - m0 < len(labels)]
    return Axis(pairs, scale), pairs
