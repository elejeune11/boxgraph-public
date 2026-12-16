"""Shared reading code for Fig. 5 (PDF p. 8): four line plots of group means against a categorical
condition axis (Rest, 1 min, 50% Peak, Peak, Hyperaemia), one series per group: normal CFR (blue
squares), functional MVD (orange triangles), structural MVD (red circles). Each mean carries an
error bar drawn upward only (a stem and a cap above the marker).

Calibration, from the image (resolution independent):
- dark ink: channel mean below 110. The y axis is the leftmost column whose longest dark run is
  over 40% of the crop height; the x axis the lowest row whose longest dark run is over 40% of
  the width. Their thickness is the line width `lw`;
- y ticks point left from the y axis: runs of rows where ink continues from the axis more than
  1.5 lw to the left and less than 8% of the width (the tick labels stand apart, past a gap).
  Their number must equal the number of printed labels; they are matched from the x axis upward
  and a straight line is fitted (rows -> value); the largest misfit (px) widens every interval;
- x ticks point down from the x axis: runs of columns where ink continues below it, right of the
  y axis. There must be 5; they are the categories 1..5.

A series is the pixels of its colour (`COLORS`). At each category, a band of +/- 4% of the
category spacing around the tick column is narrower than a marker and wider than the error-bar
stem. Rows where at least 60% of the band is the series colour are "wide": the marker (the
thickest run of wide rows) and the cap of the error bar (a thin run above it, joined to the marker
by the stem). The value is the middle row of the marker run; the bar's upper end is the middle
row of the cap. A marker partly covered by another series' marker gives a thinner run than the
series' usual marker (median over the categories): its middle is then uncertain by half the
missing thickness, which widens the interval; a run under 30% of the usual thickness is a hidden
marker (no value). Triangles (orange) lose their narrow apex rows from the run, so their
interval is widened by a fifth of the marker height. The lower end of the bar is not drawn: it is taken as the mirror of the upper
end about the mean. A stem shorter than the cap's own thickness is a bar hidden in the marker:
the bar is reported as at most the marker's half height.
"""

import numpy as np

DARK = 110

COLORS = {
    # (R, G, B) tests on uint8 channels
    "blue": lambda r, g, b: (b > 150) & (r < 110) & (g < 130),
    "red": lambda r, g, b: (r > 170) & (g < 110) & (b < 110),
    "orange": lambda r, g, b: (r > 190) & (g >= 115) & (g < 210) & (b < 110),
}


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def calibrate(image, y_labels):
    rgb = image[..., :3].astype(int)
    dark = rgb.mean(axis=2) < DARK
    H, W = dark.shape
    colrun = np.array([_longest(dark[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.4 * H)
    ya0 = int(cols[0])
    ya1 = int(cols[cols - ya0 < 0.02 * W].max()) + 1
    rowrun = np.array([_longest(dark[r]) for r in range(H)])
    rows = np.flatnonzero(rowrun > 0.4 * W)
    xa1 = int(rows.max()) + 1
    xa0 = int(rows[xa1 - rows < 0.02 * H].min())
    lw = max(ya1 - ya0, xa1 - xa0, 1)
    # y ticks: ink continuing left of the axis
    left = np.zeros(H, int)
    for r in range(H):
        n = 0
        while ya0 - 1 - n >= 0 and dark[r, ya0 - 1 - n]:
            n += 1
        left[r] = n
    yt = [(s + e - 1) / 2.0 for s, e in _runs((left > 1.5 * lw) & (left < 0.08 * W)) if e - s < 4 * lw]
    yt = sorted(yt, reverse=True)  # from the x axis upward
    if len(yt) != len(y_labels):
        raise RuntimeError(f"found {len(yt)} y ticks for {len(y_labels)} labels: {yt}")
    by, ay = np.polyfit(yt, y_labels, 1)
    mis_y = float(np.max(np.abs(np.array(y_labels) - (ay + by * np.array(yt))) / abs(by)))
    # x ticks: ink continuing below the x axis
    down = np.zeros(W, int)
    for c in range(W):
        n = 0
        while xa1 + n < H and dark[xa1 + n, c]:
            n += 1
        down[c] = n
    xt = [(s + e - 1) / 2.0 for s, e in _runs((down > 1.5 * lw) & (down < 0.1 * H)) if s > ya1 + lw and e - s < 4 * lw]
    if len(xt) != 5:
        raise RuntimeError(f"found {len(xt)} x ticks, expected 5 categories: {xt}")
    return dict(rgb=rgb, H=H, W=W, ya1=ya1, xa0=xa0, lw=lw, ay=float(ay), by=float(by), mis=max(mis_y, 0.5),
                xt=xt, top=int(min(yt)))


def _marker_runs(mask, cx, half, top, bottom):
    c0, c1 = int(round(cx - half)), int(round(cx + half)) + 1
    band = mask[top:bottom, c0:c1]
    count = band.sum(axis=1)
    wide = count >= 0.6 * (c1 - c0)
    return [(s + top, e + top) for s, e in _runs(wide)], count


def read_series(image, y_labels, color, at=None):
    """Read every category, then return those asked for in `at` (all when empty)."""
    res = _read_all(image, y_labels, color)
    want = {int(round(float(a))) for a in (at or [])}
    return [r for r in res if not want or int(r["x"]) in want]


def _read_all(image, y_labels, color):
    cal = calibrate(image, y_labels)
    r, g, b = (cal["rgb"][..., i] for i in range(3))
    mask = COLORS[color](r, g, b)
    xt = cal["xt"]
    spacing = float(np.median(np.diff(xt)))
    half = 0.04 * spacing
    top, bottom = max(cal["top"] - int(0.05 * cal["H"]), 0), cal["xa0"]
    found = []
    for cx in xt:
        runs, count = _marker_runs(mask, cx, half, top, bottom)
        if not runs:
            found.append(None)
            continue
        m = max(runs, key=lambda se: se[1] - se[0])
        found.append((m, runs, count))
    thick = [f[0][1] - f[0][0] for f in found if f is not None]
    if not thick:
        raise RuntimeError(f"no {color} marker found")
    T = float(np.median(thick))
    lw = cal["lw"]
    res = []
    for i, (cx, f) in enumerate(zip(xt, found)):
        x = float(i + 1)
        if f is None or (f[0][1] - f[0][0]) < 0.3 * T:
            res.append({"x": x, "y": None, "note": f"no {color} marker visible at category {i + 1}: hidden under another series"})
            continue
        (s, e), runs, count = f
        t = e - s
        mid = (s + e - 1) / 2.0
        extra = max(T - t, 0) / 2.0
        # a triangle's apex rows are narrower than 60% of the band and drop out of the run, so its
        # middle sits low by up to about a fifth of its height: widen by that
        tri = 0.2 * T if color == "orange" else 0.0
        err = 2.0 + 0.1 * T + cal["mis"] + extra + tri
        y = cal["ay"] + cal["by"] * mid
        dy = abs(cal["by"]) * err
        note = f"{color} marker rows {s}-{e - 1} (usual thickness {T:.0f} px) at column {cx:.0f}"
        if extra > 0.1 * T:
            note += f"; partly hidden ({t} of {T:.0f} px visible), centre uncertain by {extra:.0f} px"
        row = {"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(cx), float(mid)],
               "px_lo": mid + err, "px_hi": mid - err}
        # the error bar: the nearest thin wide run above the marker, joined to it by the stem
        caps = [(cs, ce) for cs, ce in runs if ce <= s and (ce - cs) < 0.5 * T]
        cap = None
        if caps:
            cs, ce = max(caps, key=lambda se: se[1])
            stem = count[ce - top:s - top] if s > ce else np.array([1])
            if np.all(stem > 0):
                cap = (cs, ce)
        if cap is not None and s - cap[1] >= lw:
            cmid = (cap[0] + cap[1] - 1) / 2.0
            bar_hi = cal["ay"] + cal["by"] * cmid
            bar_lo = 2 * y - bar_hi
            be = abs(cal["by"]) * (2.0 + cal["mis"] + (cap[1] - cap[0]) / 2.0 + extra)
            row.update(bar_lo=float(bar_lo), bar_hi=float(bar_hi), bar_lo_outer=float(bar_lo - be),
                       bar_hi_outer=float(bar_hi + be))
            note += f"; error bar cap at row {cmid:.0f} (upper end only drawn; lower end mirrored)"
        else:
            hh = abs(cal["by"]) * T / 2.0
            row.update(bar_lo=float(y - hh), bar_hi=float(y + hh), bar_lo_outer=float(y - hh - dy),
                       bar_hi_outer=float(y + hh + dy))
            note += "; error bar hidden in the marker: at most the marker's half height"
        row["note"] = note
        res.append(row)
    return res
