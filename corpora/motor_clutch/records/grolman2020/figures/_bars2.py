"""Reader for the bar charts of SI Figs. S15a, S15b and S18b (PDF pp. 20, 23): bars (outlined,
hatched or filled) with an error bar through each bar's centre and, in S15, the individual
measurements drawn as markers over the bars and error bars.

From the image only:
- y calibration: _box.py's `panels` and `calibrate` (tick marks matched in order to the printed
  labels; misfit reported);
- bar centres: given by the caller as the category ticks under the x axis (one tick per bar), or,
  for grouped bars, as the columns where each bar's fill colour stands on the axis;
- bar top: going down from the top of the image, the first row where the bar's outline (or fill)
  colour covers at least 85% of the bar's middle [c - 0.3 s, c + 0.3 s] (s the bar pitch); the
  markers and error-bar caps are narrower.  For an outlined bar the value is the middle of the
  top outline (the rows covered as fully); for a filled bar (covered over more than 40 rows) it
  is the top edge;
- error bars: a cap is a group of at most 20 rows where the error-bar colour runs unbroken
  through the bar's centre column over at least 2.5 times the stem width (and under 0.7 s), with
  only the stem (or nothing) 4 rows above and below.  The upper cap is the nearest such group
  above the bar top, the lower the nearest below it (inside the bar).  A marker drawn on the cap
  makes it fail the test: that end is then not read, and the reading says so.  A lower end that
  is not found is taken as the mirror of the upper (the bar or a marker hides it), and the
  reading says so."""
import importlib.util
from pathlib import Path

import numpy as np


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mask(im, colour):
    f = im.astype(float)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx, mn = f.max(axis=2), f.min(axis=2)
    if colour == "black":
        return (f.mean(axis=2) < 110) & (mx - mn < 60)
    if colour == "grey":          # grey fill (S15b non-binding)
        return (f.mean(axis=2) > 130) & (f.mean(axis=2) < 200) & (mx - mn < 40)
    if colour == "red":
        return (r - np.maximum(g, b) > 60) & (r > 150)
    if colour == "blue":
        return (b - np.maximum(r, g) >= 60) & (b >= 120)
    if colour == "navy":
        return (b - np.maximum(r, g) >= 40) & (b >= 60)
    raise ValueError(colour)


def _run_through(row, c):
    """Length of the run of True through column c (0 if row[c] is False); a run that is not
    centred on c (one side more than 30% longer than the other, beyond 4 px) counts as 0, so a
    marker beside the stem is not taken for a cap."""
    if not row[c]:
        return 0
    a = c
    while a > 0 and row[a - 1]:
        a -= 1
    b = c
    while b + 1 < len(row) and row[b + 1]:
        b += 1
    left, right = c - a, b - c
    if abs(left - right) > max(4, 0.3 * (b - a + 1)):
        return 0
    return b - a + 1


def _caps(m, c, r_from, r_to, s):
    """Cap row groups between rows r_from < r_to (see the module docstring)."""
    widths = {r: _run_through(m[r], c) for r in range(max(0, r_from - 30), min(m.shape[0], r_to + 30))}
    stem = [w for w in widths.values() if 0 < w < 0.12 * s]
    stem_w = float(np.median(stem)) if stem else 6.0
    rows = [r for r in range(r_from, r_to) if 2.5 * stem_w <= widths.get(r, 0) < 0.7 * s]
    groups = []
    for r in rows:
        if groups and r - groups[-1][-1] <= 1:
            groups[-1].append(r)
        else:
            groups.append([r])
    caps = []
    for g in groups:
        if len(g) > 20:
            continue
        above, below = widths.get(g[0] - 4, 0), widths.get(g[-1] + 4, 0)
        if above <= 1.5 * stem_w and below <= 1.5 * stem_w:
            caps.append((g[0] + g[-1]) / 2 + 0.5)
    return caps, stem_w


def calibrate(B, im, labels):
    """Axes of a chart whose ticks may be as thick as 40 px (S15b): the y axis is _box.py's first
    `panels` axis; the y ticks are the groups of at most 40 rows whose dark run left of the axis
    is at least 70% of the longest, matched in order (bottom to top) to the printed labels and
    fitted with a line; the x axis is the dark row band starting at the y axis's foot; the
    category ticks are the dark runs of 15-100 rows straight under it, at most 40 columns wide."""
    d = B._dark(im)
    H, W = d.shape
    ax = B.panels(im)[0]
    c0, c1 = ax[0], ax[1]
    lens = {r: B._run_from(d[r, :c0][::-1]) for r in range(H)}
    groups = [g for g in B._groups([r for r, n in lens.items() if n >= 10]) if len(g) <= 40]
    marks = [((g[0] + g[-1]) / 2 + 0.5, max(lens[r] for r in g)) for g in groups]
    longest = max(n for _, n in marks)
    major = sorted([p for p, n in marks if n >= 0.7 * longest], reverse=True)
    if len(major) != len(labels):
        raise ValueError(f"found {len(major)} major y ticks {major}, expected {len(labels)}")
    p, v = np.array(major), np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    misfit = float(np.max(np.abs(p - (v - a) / b)))
    # the x axis: rows of ink (any colour: filled bars are drawn over the axis line) running on
    # from the y axis over most of the width, near the y axis's foot
    f = im.astype(float)
    ink = (f.mean(axis=2) < 200) | (f.max(axis=2) - f.min(axis=2) > 60)
    rows = [r for r in range(max(0, ax[3] - 60), H) if B._run_from(ink[r, c0:]) >= 0.6 * (W - c0)]
    rows = [r for r in rows if d[r, c0:].mean() > 0.2]
    x_top, x_bot = min(rows), max(rows)
    lx = {c: B._run_from(d[x_bot + 1:, c]) for c in range(c1 + 3, W)}
    cats = [(g[0] + g[-1]) / 2 + 0.5 for g in B._groups([c for c, n in lx.items() if 15 <= n <= 100])
            if len(g) <= 40]
    return dict(a=a, b=b, scale="linear", misfit=max(misfit, 0.5), cats=cats, x_row=x_top,
                ticks=len(major), ax_col=c1)


def read_bars(im, labels, bars, pitch_from="ticks", fill_colours=("black", "red", "blue")):
    """`bars`: list of (centre index, x value, bar colour, error-bar colour).  With pitch_from
    'ticks' the centre index is a category tick under the x axis; with 'fill' it is the index of
    the bar among the runs of fill (in any of `fill_colours`) standing on the axis, left to
    right."""
    B = _box()
    ax = B.panels(im)[0]
    cal = calibrate(B, im, labels)
    axis_row = int(cal["x_row"])
    if pitch_from == "ticks":
        centres = cal["cats"]
    else:
        # adjacent bars of different colours touch: find the runs of each colour separately
        centres = []
        for col in fill_colours:
            row = mask(im, col)[axis_row - 30].copy()
            row[:ax[1] + 5] = False
            runs = [g for g in B._groups(np.nonzero(row)[0].tolist(), gap=2) if len(g) >= 40]
            centres += [(g[0] + g[-1]) / 2 + 0.5 for g in runs]
        centres = sorted(centres)
    s = float(np.median(np.diff(centres)))
    base = f"{cal['ticks']} y ticks matched (misfit {cal['misfit']:.1f} px); {len(centres)} bar centres, pitch {s:.0f} px"
    out, left = [], []
    for ci, xv, colour, ecolour in bars:
        if ci >= len(centres):
            left.append(f"x = {xv:g}: bar {ci} not found")
            continue
        c = centres[ci]
        m = mask(im, colour)
        lo_c, hi_c = int(c - 0.3 * s), int(c + 0.3 * s)
        cov = m[:, lo_c:hi_c].mean(axis=1)
        if pitch_from == "fill":
            # a filled bar: its top is where the fill ends going up from the axis (a significance
            # bar above it is not reached); any ink counts as fill, so that the error bar drawn
            # inside the bar (with its anti-aliased edges) does not stop the scan
            f = im[:, lo_c:hi_c].astype(float)
            ink = (f.mean(axis=2) < 200) | (f.max(axis=2) - f.min(axis=2) > 60)
            cov = ink.mean(axis=1)
            r = axis_row - 4
            while r > 0 and cov[r] >= 0.85:
                r -= 1
            top, t = r + 1, axis_row - 4 - r
        else:
            full = np.nonzero(cov[:axis_row - 3] >= 0.85)[0]
            if len(full) == 0:
                left.append(f"x = {xv:g}: no bar top")
                continue
            top = int(full[0])
            t = 0
            while top + t < axis_row - 3 and cov[top + t] >= 0.85:
                t += 1
        if t > 40:
            mid, kind = float(top), "filled bar: value at its top edge"
            t_eff = 4
        else:
            mid, kind = top + t / 2, f"outlined bar: value at the middle of its top outline (rows {top}-{top + t - 1})"
            t_eff = t
        h = t_eff / 2 + 1.5 + cal["misfit"]
        y = B.to_value(cal, mid)
        d = {"x": xv, "y": float(y), "lo": float(B.to_value(cal, mid + h)), "hi": float(B.to_value(cal, mid - h)),
             "px": [c, mid], "note": base + f"; bar centre column {c:.0f}; " + kind}
        em = mask(im, ecolour)
        cc = int(round(c))
        up, _ = _caps(em, cc, 0, top - 2, s)
        dn, _ = _caps(em, cc, top + t_eff + 2, axis_row - 5, s)
        up_end = max(up) if up else None          # the nearest cap above the bar top
        dn_end = min(dn) if dn else None          # the nearest cap below it
        if up_end is not None:
            hi = B.to_value(cal, up_end)
            if dn_end is not None:
                lo = B.to_value(cal, dn_end)
                d["note"] += f"; error bar caps at rows {up_end:.0f} and {dn_end:.0f}"
                px_hi = dn_end
            else:
                lo = 2 * y - hi
                px_hi = 2 * mid - up_end
                d["note"] += (f"; upper cap at row {up_end:.0f}; lower cap not found (hidden by the bar or a "
                              "marker): taken as the mirror of the upper")
            pad = abs(cal["b"]) * (6 + cal["misfit"])
            d.update(bar_lo=float(min(lo, hi)), bar_hi=float(max(lo, hi)),
                     bar_lo_outer=float(min(lo, hi) - pad), bar_hi_outer=float(max(lo, hi) + pad),
                     px_lo=up_end, px_hi=px_hi)
        else:
            d["note"] += "; no isolated error-bar cap above the bar (a marker lies on it, or none is drawn): error bar not read"
        out.append(d)
    if left:
        for d in out:
            d["note"] += "; left out: " + "; ".join(left)
    return sorted(out, key=lambda d: d["x"])
