"""Reader for the Fig. 4F histograms (PDF p. 5): FAK cluster nearest-neighbour distance, one
framed panel per gel, hatched bars in the gel's colour and a yellow bar marking the printed mean.

From the image only:
- y calibration: _box.py's `panels` and `calibrate` on the panel's left frame line (the y axis):
  tick marks matched in order to the printed count labels the caller gives (tick lengths capped
  at 12 px, see `calibrate`);
- x calibration: the x axis is the frame's bottom line (its full thickness found as the rows
  dark over most of the frame width); the major tick marks are the dark runs at least 15 rows
  long straight under it, right of the y axis, matched in order to the printed labels 1 ... 5
  (where the raster draws a minor tick as long, the five on the most regular grid with the y
  axis as 0 are taken), fitted with a line (misfit reported);
- the histogram, as a step curve (`steps_at`): for a column, going up from the x axis through
  the hatching, the highest ink row of the bar colour before a gap of more than 45 rows (the
  hatching gaps are about 30 rows at 1200 dpi; the printed text sits further above);
- the mean marker (`means`): the columns holding yellow ink; its centre is their middle.

The rendered figure is an upscaled raster (blocks of about 6 x 6 pixels at 1200 dpi), so one
source pixel (6 px) enters every interval."""
import importlib.util
import itertools
from pathlib import Path

import numpy as np

SRC_PX = 6.0


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ink(im, colour):
    f = im.astype(float)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx, mn = f.max(axis=2), f.min(axis=2)
    if colour == "black":
        return (f.mean(axis=2) < 140) & (mx - mn < 60)
    if colour == "red":
        return (r - np.maximum(g, b) > 40) & (r > 120)
    if colour == "navy":
        return (b - np.maximum(r, g) >= 40) & (b >= 60)
    raise ValueError(colour)


def _yellow(im):
    f = im.astype(float)
    return (f[..., 0] > 150) & (f[..., 1] > 150) & (f[..., 2] < 110)


def calibrate(im, labels):
    B = _box()
    ax = B.panels(im)[0]
    # tick lengths are capped at 12 px: the upscaled raster draws some major ticks 12 px long and
    # others 24 px, and the frame's top line (the top label's tick) is 12 px
    cal = B.calibrate(im, ax, im.shape[1], labels, tick_cap=12)
    d = B._dark(im)
    H, W = d.shape
    c_lo = ax[1] + 10
    # the frame's right side: the last column where the x-axis row is dark
    c_hi = int(np.nonzero(d[int(cal["x_row"])])[0].max())
    xr = int(cal["x_row"])
    rows = [r for r in range(max(0, xr - 25), min(H, xr + 25)) if d[r, c_lo:c_hi - 10].mean() > 0.6]
    axis_bottom = max(rows)
    lx = {c: B._run_from(d[axis_bottom + 1:, c]) for c in range(ax[1] + 5, W)}
    majors = []
    for g in B._groups([c for c, n in lx.items() if 15 <= n <= 80]):
        if len(g) <= 14:
            majors.append((g[0] + g[-1]) / 2 + 0.5)
    xv = np.arange(1, 6, dtype=float)
    if len(majors) < 5:
        raise ValueError(f"found {len(majors)} major x ticks {majors}, expected 5 (labels 1-5)")
    if len(majors) > 5:
        x0col = (ax[0] + ax[1]) / 2 + 0.5

        def resid(sel):
            p = np.array([x0col] + list(sel))
            v = np.arange(0, 6, dtype=float)
            b, a = np.polyfit(p, v, 1)
            return float(np.max(np.abs(p - (v - a) / b)))
        majors = list(min(itertools.combinations(majors, 5), key=resid))
    bx, ax0 = np.polyfit(np.array(majors), xv, 1)
    xmis = float(np.max(np.abs(np.array(majors) - (xv - ax0) / bx)))
    cal.update(bx=bx, ax0=ax0, xmisfit=max(xmis, 0.5), frame_left=ax[1], frame_right=c_hi)
    return B, cal


def _x(cal, col):
    return cal["ax0"] + cal["bx"] * col


def steps_at(im, labels, colour, at):
    """The histogram read as a step curve at the given distances: the bar height over each x.
    The bin edges cannot be located reliably in this upscaled raster (a bin is about 6 source
    pixels wide, and a grid fit locks onto the raster's 6-px blocks), so no bin is assumed: the
    value is the bar top over the column of x, and the interval spans every bar top within
    +/- 0.05 um (about half a bin) of x, plus the outline and calibration widths."""
    B, cal = calibrate(im, labels)
    ink = _ink(im, colour) | B._dark(im)
    colour_ink = _ink(im, colour)
    yel = _yellow(im)
    ycols = np.nonzero(yel.sum(axis=0) >= 10)[0]
    y_lo, y_hi = (ycols.min() - 6, ycols.max() + 6) if len(ycols) else (-1, -1)
    # the x axis line in any ink (a coloured baseline may be drawn over the black axis)
    c_lo, c_hi = int(cal["frame_left"]) + 10, int(cal["frame_right"]) - 10
    xr = int(cal["x_row"])
    rows = [r for r in range(max(0, xr - 25), xr + 25) if ink[r, c_lo:c_hi].mean() > 0.6]
    a_top = min(rows)

    def top_at(c):
        r, last, gap = a_top - 1, None, 0
        while r > 0 and gap <= 45:
            if colour_ink[r, c]:
                last, gap = r, 0
            else:
                gap += 1
            r -= 1
        return last if last is not None else a_top

    half = abs(0.05 / cal["bx"])
    out = []
    note0 = (f"{cal['ticks']} y ticks matched (misfit {cal['misfit']:.1f} px), 5 x ticks matched "
             f"(misfit {cal['xmisfit']:.1f} px); x axis line from row {a_top}")
    for x in at:
        c = int(round((x - cal["ax0"]) / cal["bx"]))
        if y_lo <= c + half and c - half <= y_hi:
            out.append({"x": x, "y": None, "note": "under the yellow mean marker: the bars are hidden"})
            continue
        tops = [top_at(cc) for cc in range(int(c - half), int(c + half) + 1)]
        t0 = top_at(c)
        th = 0
        while th < 12 and t0 + th < a_top and colour_ink[t0 + th, c]:
            th += 1
        th = max(th, int(SRC_PX))
        pad = th / 2 + SRC_PX / 2 + cal["misfit"]
        if t0 < a_top - 2:
            mid = t0 + th / 2
            y = max(B.to_value(cal, mid), 0.0)
            note = note0 + f"; bar top at row {t0}"
        else:
            mid, y = float(a_top), 0.0
            note = note0 + "; no bar above the axis: count 0"
        hi = B.to_value(cal, min(tops) + th / 2 - pad)
        lo = max(B.to_value(cal, max(tops) + th / 2 + pad), 0.0)
        out.append({"x": x, "y": float(y), "lo": float(min(lo, y)), "hi": float(max(hi, y)),
                    "px": [c, mid], "note": note + f"; tops within +/- {half:.0f} px: rows {min(tops)}-{max(tops)}"})
    return out


def split_panels(im, n):
    """The panels side by side in one crop: cut at the middles of the n - 1 widest runs of
    columns without any ink."""
    f = im.astype(float)
    blank = ((f.mean(axis=2) > 235) & (f.max(axis=2) - f.min(axis=2) < 30)).all(axis=0)
    B = _box()
    runs = [g for g in B._groups(np.nonzero(blank)[0].tolist()) if g[0] > 0 and g[-1] < im.shape[1] - 1]
    runs = sorted(sorted(runs, key=len, reverse=True)[:n - 1], key=lambda g: g[0])
    cuts = [0] + [(g[0] + g[-1]) // 2 for g in runs] + [im.shape[1]]
    return [(cuts[i], cuts[i + 1]) for i in range(n)]


def means(im, labels_per_panel, xvals):
    """One crop holding all panels; returns each panel's mean marker at its x value."""
    out = []
    for (c0, c1), labels, xv in zip(split_panels(im, len(xvals)), labels_per_panel, xvals):
        for d in mean_marker(im[:, c0:c1], labels, xv):
            if "px" in d:
                d["px"] = [d["px"][0] + c0, d["px"][1]]
            d["note"] = f"panel columns {c0}-{c1}; " + d["note"]
            out.append(d)
    return sorted(out, key=lambda d: d["x"])


def mean_marker(im, labels, xv):
    B, cal = calibrate(im, labels)
    yel = _yellow(im)
    cols = np.nonzero(yel.sum(axis=0) >= 10)[0]
    if len(cols) == 0:
        return [{"x": xv, "y": None, "note": "no yellow marker found"}]
    g = max(B._groups(cols.tolist(), gap=2), key=len)
    cm = (g[0] + g[-1]) / 2 + 0.5
    h = SRC_PX + cal["xmisfit"]
    rows = np.nonzero(yel[:, g[0]:g[-1] + 1].any(axis=1))[0]
    return [{"x": xv, "y": float(_x(cal, cm)), "lo": float(_x(cal, cm - h)), "hi": float(_x(cal, cm + h)),
             "px": [cm, float(rows.mean())],
             "note": f"yellow marker columns {g[0]}-{g[-1]}, centre {cm:.1f}; 5 x ticks matched "
                     f"(misfit {cal['xmisfit']:.1f} px); interval: one source pixel plus the misfit"}]
