"""Shared reading code for Fig. 4 C (PDF p. 8): onset rapidness (phase slope, 1/ms) against the
distance from the soma where the spike is measured (um), for three models (adapted from ref.
39): filled circles (Uniform Axon), open circles (Soma + Axon) and open stars
(Dend+Soma+Axon), each with a black line.

The panel is a bitmap embedded at low resolution: rendered at 1500 dpi it is made of blocks of
10 x 10 px. Every interval is at least half a block.

Calibration, from the image (ink: mean grey level under 170, which takes in the light grey
axes):
- the y axis is the column band whose longest ink run is over 40% of the crop height; the x
  axis is the lowest row band whose longest run is over 45% of the width;
- y ticks point left from the y axis (rows above the x axis where ink continues 5-60 px left of
  it). The long ones (over 1.5 x the shortest) carry the labels 10, 20, 30 from the bottom; a
  line through them assigns each short tick the nearest multiple of 5, and a straight line is
  fitted on all of them together with the x axis itself at 0 (labelled "0");
- x ticks point down from the x axis (columns where ink continues 5-60 px below it, within the
  axis' extent). The long ones carry the labels 0, 10, ..., 70 in order; short ones are matched
  to the nearest multiple of 5 and a line is fitted on all;
- the misfit is the largest distance (px) of a tick from its fitted position.

Markers, by shape (the legend's markers are left out: holes and blobs in the top 40% of the
crop right of its first third, where the legend is, are not data):
- open circles and stars are white shapes enclosed by ink (holes of the ink mask) about as wide
  as high (ratio 0.6-1.6) and filling over 70% of the ellipse in their bounding box (the
  blurred star's inside is roundish too; gaps between two lines are long and thin). They are
  told apart by size: a circle's inside is over half the largest such hole's area, a star's
  between 10% and 40% of it (here about 2500 px against 600 px). Both are drawn over the lines
  (their insides are whole), so the
  hole's centroid is the marker's centre: read to half a block, the calibration misfit and, for
  a star, a tenth of the hole's height (the blurred star's inside need not be symmetric);
- filled circles are found by their dark core: ink more than 0.6 R from any paper pixel, where
  R, the marker radius, is half the height of the open circles' outer outline (the median over
  the circles found of the hole's height plus twice the outline width, the outline width being
  the ink run above the hole: below it a filled circle may touch). Each core group's centroid is a centre. Where an open circle is
  drawn over a filled one (the open circle's centre less than 2 R above the core, within R in
  x), the filled circle's upper part is hidden: its centre is then the lowest ink row below the
  core less R, read to a block more. Where no core is left at all (only the lower edge of the
  filled circle shows under the open one), an open circle whose ink below its hole reaches more
  than R + a block below its centre has a filled circle under it, centred at that lowest ink
  row less R, read to a block more;
- at each x asked, the marker of the series whose centre column is nearest, within 30 px, is
  taken; none: not read.
"""

import numpy as np
from scipy import ndimage as ndi

BLOCK = 10.0


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def _assign(px, lengths, long_labels, step):
    """Fit through the long ticks, then give every tick the nearest multiple of step."""
    lengths = np.array(lengths, float)
    longs = [p for p, n in zip(px, lengths) if n > 1.5 * lengths.min()]
    if len(longs) != len(long_labels):
        raise RuntimeError(f"long ticks {longs} do not match {long_labels}")
    b0, a0 = np.polyfit(longs, long_labels, 1)
    vals = [step * round((a0 + b0 * p) / step) for p in px]
    return list(px), vals


def calibrate(image):
    rgb = image[..., :3].astype(float)
    dark = 255.0 - rgb.mean(axis=2)
    ink = dark > 85
    H, W = ink.shape
    colrun = np.array([_longest(ink[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.4 * H)
    ya0, ya1 = int(cols.min()), int(cols.max())
    rowrun = np.array([_longest(ink[k]) for k in range(H)])
    rows = np.flatnonzero(rowrun > 0.45 * W)
    bands = _runs(np.isin(np.arange(H), rows))
    xa0, xa1 = bands[-1][0], bands[-1][1] - 1
    left = np.zeros(H, int)
    for k in range(xa0):
        n = 0
        while ya0 - 1 - n >= 0 and ink[k, ya0 - 1 - n]:
            n += 1
        left[k] = n
    yr = [((s + e - 1) / 2.0, int(left[s:e].max())) for s, e in _runs((left > 4) & (left < 60))]
    yr.sort(key=lambda t: -t[0])
    ypx, yv = _assign([p for p, _ in yr], [n for _, n in yr], [10, 20, 30], 5)
    ypx.append((xa0 + xa1) / 2.0)
    yv.append(0)
    xs, xe = ya0, int(np.flatnonzero(ink[(xa0 + xa1) // 2]).max())
    down = np.zeros(W, int)
    for c in range(xs, xe + 1):
        n = 0
        while xa1 + 1 + n < H and ink[xa1 + 1 + n, c]:
            n += 1
        down[c] = n
    xr = [((s + e - 1) / 2.0, int(down[s:e].max())) for s, e in _runs((down > 4) & (down < 60))]
    lens = np.array([n for _, n in xr], float)
    n_long = int((lens > 1.5 * lens.min()).sum())
    xpx, xv = _assign([p for p, _ in xr], lens, list(range(0, 10 * n_long, 10)), 5)
    by, ay = np.polyfit(ypx, yv, 1)
    bx, ax = np.polyfit(xpx, xv, 1)
    my = float(np.max(np.abs(np.array(yv) - (ay + by * np.array(ypx))) / abs(by)))
    mx = float(np.max(np.abs(np.array(xv) - (ax + bx * np.array(xpx))) / abs(bx)))
    return dict(dark=dark, ink=ink, H=H, W=W, ya1=ya1, xa0=xa0, ax=ax, bx=bx, ay=ay, by=by,
                mis=max(mx, my), n_long_x=n_long)


def _plot_mask(cal):
    H, W = cal["H"], cal["W"]
    m = np.zeros((H, W), bool)
    m[: cal["xa0"] - 5, cal["ya1"] + 5:] = True
    m[: int(0.4 * H), W // 3:] = False
    return m


def _holes(cal):
    ink = cal["ink"]
    holes = ndi.binary_fill_holes(ink) & ~ink & _plot_mask(cal)
    lab, n = ndi.label(holes)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        area = len(rr)
        out.append(dict(row=float(rr.mean() + sl[0].start), col=float(cc.mean() + sl[1].start),
                        h=h, w=w, area=area, circ=area / (np.pi * h * w / 4.0), bottom=sl[0].stop))
    return out


def markers(cal, kind):
    hs = [h for h in _holes(cal) if 0.6 <= h["w"] / h["h"] <= 1.6 and h["circ"] > 0.7]
    big = max(h["area"] for h in hs)
    circles = [h for h in hs if h["area"] > 0.5 * big]
    if kind == "open":
        return [dict(h, err=0.0, note=f"open circle (hole of {h['area']} px)") for h in circles]
    if kind == "star":
        return [dict(h, err=0.1 * h["h"], note=f"star (hole of {h['area']} px)") for h in hs
                if 0.1 * big <= h["area"] <= 0.4 * big]
    ink = cal["ink"]
    widths = []
    for h in circles:
        c, r = int(round(h["col"])), h["bottom"] - h["h"] - 1
        n = 0
        while r - n >= 0 and ink[r - n, c]:
            n += 1
        widths.append(h["h"] + 2 * n)
    R = float(np.median(widths)) / 2.0
    edt = ndi.distance_transform_edt(ink)
    core = (edt > 0.6 * R) & _plot_mask(cal)
    lab, n = ndi.label(core)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        row, col = float(rr.mean() + sl[0].start), float(cc.mean() + sl[1].start)
        covered = any(abs(h["col"] - col) < R and 0 < row - h["row"] < 2 * R for h in circles)
        if covered:
            c = int(round(col))
            r = int(round(row))
            while r + 1 < cal["H"] and ink[r + 1, c]:
                r += 1
            out.append(dict(row=r - R, col=col, err=BLOCK,
                            note=f"filled circle partly hidden under an open circle: centre = its lowest "
                                 f"ink row {r} less R = {R:.1f}"))
        else:
            out.append(dict(row=row, col=col, err=0.0, note=f"filled circle (dark core; R = {R:.1f})"))
    # filled circles hidden so far under an open circle that no dark core is left: the ink below
    # the open circle's hole reaches further down than the open circle's own outline
    for h in circles:
        if any(abs(m["col"] - h["col"]) < R for m in out):
            continue
        c = int(round(h["col"]))
        r = h["bottom"]
        while r + 1 < cal["H"] and ink[r + 1, c]:
            r += 1
        if r - h["row"] > R + BLOCK:
            out.append(dict(row=r - R, col=h["col"], err=BLOCK,
                            note=f"filled circle hidden under an open circle except its lower edge: centre = "
                                 f"its lowest ink row {r} less R = {R:.1f}"))
    return out


def read_series(image, at, kind):
    cal = calibrate(image)
    ms = markers(cal, kind)
    out = []
    for x in at:
        c = (float(x) - cal["ax"]) / cal["bx"]
        near = [m for m in ms if abs(m["col"] - c) <= 30]
        if not near:
            out.append({"x": float(x), "y": None, "note": f"no {kind} marker within 30 px of column {c:.0f}"})
            continue
        m = min(near, key=lambda m: abs(m["col"] - c))
        err = BLOCK / 2 + cal["mis"] + m["err"]
        row = m["row"]
        out.append({"x": float(x), "y": float(cal["ay"] + cal["by"] * row),
                    "lo": float(cal["ay"] + cal["by"] * (row + err)),
                    "hi": float(cal["ay"] + cal["by"] * (row - err)),
                    "px": [m["col"], row], "px_lo": row - err, "px_hi": row + err,
                    "note": f"{m['note']}; centre column {m['col']:.0f} "
                            f"(x there {cal['ax'] + cal['bx'] * m['col']:.2f}), row {row:.0f}"})
    return out
