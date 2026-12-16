"""Shared reading code for Fig. 9B (PDF p. 13): relative sensitivity index I [%] of a PPG index to
six properties, as six blue bars with black outlines (left to right: heart rate, stroke volume,
duration of systole, large artery diameter, pulse wave velocity, peripheral vascular resistance).

Calibration, all from the image: the frame is the outermost bands of long dark rows (top, bottom) and
columns (left, right) (dark = grey < 128, long = over 60% of the longest). The y ticks are short dark
runs (8-60 px) standing right from the left frame line; the tick at 0 lies under the zero line and is
not found, so the spec lists only the other labels, matched in order and fitted by a straight line;
the largest misfit is reported and added to every interval. The zero line is the long dark row
inside the frame; its centre is reported as a check (its value should be 0).

Bars: the blue fill (B > 150, R < 60, 80 < G < 150) is split into connected pieces wider than 40 px,
taken left to right. A bar too short to show fill (only its outline) is found as a missing slot in
the even spacing of the others; its outline is then the dark run around the zero line at the slot's
centre column. The bar's value is at the middle of its far outline: the fill's far edge moved out by
half the outline thickness (measured at the bar's centre column), or for an outline-only bar the far
edge of the dark run less half of what it adds to the zero line, +/- (half the outline thickness + 2 px),
plus the y misfit + 1 px. Readings are returned with x = 1 ... 6, the bar's place from the left.
"""

import numpy as np
from scipy import ndimage


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _bands(counts):
    idx = np.flatnonzero(counts > 0.6 * counts.max())
    out, cur = [], [int(idx[0])]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(int(i))
        else:
            out.append((cur[0], cur[-1]))
            cur = [int(i)]
    out.append((cur[0], cur[-1]))
    return out


def _groups(pos):
    out, cur = [], []
    for p in sorted(pos) + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= 14:
                out.append((cur[0] + cur[-1]) / 2.0)
            cur = []
        if p is not None:
            cur.append(p)
    return out


def read_spec(image, at, spec):
    rgb = image[..., :3].astype(int)
    g = rgb.mean(axis=2)
    dark = g < 128
    rb = _bands(dark.sum(axis=1))
    cb = _bands(dark.sum(axis=0))
    top, bottom = rb[0][1] + 1, rb[-1][0]
    left, right = cb[0][1] + 1, cb[-1][0]
    yc = [r for r in range(top + 2, bottom - 2)
          if 8 <= next((n for n in range(80) if not dark[r, left + n]), 80) <= 60]
    yt = sorted(_groups(yc))
    labels = sorted(spec["y"], reverse=True)
    if len(yt) != len(labels):
        raise ValueError(f"found {len(yt)} y ticks at {[round(v) for v in yt]}, expected {len(labels)}")
    b, a = np.polyfit(yt, labels, 1)
    ym = float(np.max(np.abs((np.array(labels) - a) / b - np.array(yt))))
    # zero line: long dark rows strictly inside the frame
    inner = [r for r in range(top + 5, bottom - 5) if dark[r, left + 5:right - 5].mean() > 0.6]
    z0, z1 = min(inner), max(inner)
    zc = (z0 + z1) / 2.0
    zt = z1 - z0 + 1
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    fill = (B > 150) & (R < 60) & (G > 80) & (G < 150)
    fill[:top + 3] = False
    fill[bottom - 3:] = False
    lab, n = ndimage.label(fill)
    pieces = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        if s[1].stop - s[1].start > 40:
            pieces.append((s[1].start, s[1].stop, s[0].start, s[0].stop))
    pieces.sort()
    centres = [(p[0] + p[1]) / 2.0 for p in pieces]
    widths = [p[1] - p[0] for p in pieces]
    steps = np.diff(centres)
    step = float(np.min(steps)) if len(steps) else 0.0
    slots = []
    for i, p in enumerate(pieces):
        if i and centres[i] - centres[i - 1] > 1.5 * step:
            gap = int(round((centres[i] - centres[i - 1]) / step)) - 1
            for j in range(1, gap + 1):
                slots.append(("outline", centres[i - 1] + j * step, None))
        slots.append(("fill", centres[i], p))
    while len(slots) < 6 and step:
        last = slots[-1][1]
        if last + step < right:
            slots.append(("outline", last + step, None))
        else:
            first = slots[0][1]
            slots.insert(0, ("outline", first - step, None))
    out = []
    for i, (kind, cx, p) in enumerate(slots[:6], start=1):
        c = int(round(cx))
        if kind == "fill":
            r0, r1 = p[2], p[3] - 1
            above = (r0 + r1) / 2.0 < zc
            col = dark[:, c]
            if above:
                k = r0 - 1
                t = 0
                while col[k - t]:
                    t += 1
                end = r0 - t / 2.0
            else:
                k = r1 + 1
                t = 0
                while col[k + t]:
                    t += 1
                end = r1 + 1 + t / 2.0 - 1
            state = f"filled bar, outline {t} px"
        else:
            rs = [r for r in _runs(dark[:, c]) if r[0] <= zc <= r[1]]
            if not rs:
                out.append({"x": float(i), "y": None, "note": "no bar found in this slot"})
                continue
            r0, r1 = rs[0]
            extra_up, extra_dn = z0 - r0, r1 - 1 - z1
            t = max(extra_up, extra_dn)
            if t <= 1:
                end = zc
            elif extra_up >= extra_dn:
                end = r0 + t / 2.0
            else:
                end = r1 - 1 - t / 2.0
            state = f"outline-only bar (run {r0}-{r1}, zero line {z0}-{z1})"
        pad = max(t, 2) / 2.0 + 2.0 + ym + 1.0
        v = a + b * end
        v1, v2 = a + b * (end - pad), a + b * (end + pad)
        out.append({"x": float(i), "y": float(v), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(c), float(end)], "px_lo": float(end - pad), "px_hi": float(end + pad),
                    "note": f"{state}; zero line at {a + b * zc:+.2f}; y misfit {ym:.1f} px"})
    return out
