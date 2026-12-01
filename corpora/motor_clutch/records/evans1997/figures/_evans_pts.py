"""Shared reading code for the plotted points, histogram bars and arrows of evans1997 (scanned, black on white).

The axes are calibrated by `_evans.py` (the frame and the inward tick marks, matched to the printed labels
a stub gives); this file adds what that file does not read:

  points   open symbols (squares, triangles, circles). A stub names one clean symbol by a pixel inside its
           bounding box (`proto`); its dark pixels are the template. Every placement of the template in the
           plot is scored by the fraction of the template's ink that falls on ink (the image dilated by
           `dil` px). Placements scoring at least `min_score` are taken greedily, best first, as long as each
           new one accounts for at least `min_new` of the template's ink that no symbol already taken
           accounts for; this separates overlapping symbols. A point is the centre of its template's
           bounding box. Interval (95%): the calibration misfit plus `loc` px (where the template's centre
           sits on a scanned stroke), plus a quarter of the symbol's size when it overlaps another symbol
           (the centre of a partly hidden symbol is less sure). The symbols are drawn white-filled, so one
           behind another loses ink: a placement scoring under 0.9 is kept but called ambiguous. In tight
           clusters a hidden symbol can still be missed, or two placements can share one symbol.
  histogram  (Fig. 4: open axes, a left and a bottom line, no frame). Ticks run outward from the lines.
           Bar edges are columns standing on the bottom line that are mostly ink (scan dropouts of up to
           `edge_gap` px bridged); edge groups no taller than `tick_in` px are tick marks drawn into the plot.
           The spaces between edge groups are bins: narrow ones are the gaps between bars, ones much wider
           than a bar are empty bins. In a bin, the bar's top is the highest horizontal stroke that both edges
           run up to and that stops at the edges (the fitted curve runs on past them; it is taken only where
           both edges end at it, where the curve lies on the bar's top). Value: the stroke's centre on the
           tick calibration. In this scan the bottom line the bars stand on sits 6-10 px off the 0 tick,
           above it in some panels and below in others, so bars read up to ~0.25 off a whole count; that
           offset is added to every interval. Interval (95%): half the stroke, the y misfit, one pixel and
           the tick-to-line offset.
  arrow    a thin vertical line with a head, standing on the bottom line: its column.

Pixel positions in the stubs are for the crop at the reading's dpi.
"""
import hashlib
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

_SHARED = Path(__file__).with_name("_evans.py")
_SHA = "5c71e61f447bbf0f5e3c58884631db438112b527db2df21c13a37b354cd3b73f"


def _base():
    if hashlib.sha256(_SHARED.read_bytes()).hexdigest() != _SHA:
        raise RuntimeError("_evans.py changed; re-check the readings that use it")
    spec = importlib.util.spec_from_file_location("evans1997_fig_base", _SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _base()


def calibrate(image, spec):
    """As `_evans.calibrate`, and a label may also sit on a frame line (`x_frame` / `y_frame`, e.g.
    {"bottom": 0}): where the tick is drawn on the frame itself, the line's centre is that label's pixel."""
    m = B.dark(image, spec.get("thr", 128))
    fr = B.frame(m)
    lo, hi = spec.get("tick_len", (20, 70))
    axes = []
    for name in ("x", "y"):
        pix = B.tick_strokes(m, fr, name, lo, hi)
        labels = list(spec[name])
        fixed = []
        for side, val in spec.get(f"{name}_frame", {}).items():
            fixed.append(((fr[side][0] + fr[side][1]) / 2.0 + 0.5, val))
        ax = B.fit_axis(pix, labels)
        if fixed:
            p = np.array(list(ax["marks"]) + [f[0] for f in fixed], float)
            v = np.array(labels + [f[1] for f in fixed], float)
            b, a = np.polyfit(v, p, 1)
            res = float(np.max(np.abs(p - (a + b * v))))
            ax = {"a": a, "b": b, "misfit": max(res, 0.5), "marks": list(ax["marks"]), "frame_marks": len(fixed)}
        axes.append(ax)
    return m, fr, axes[0], axes[1]


def interior(m, fr, spec):
    """The dark mask inside the frame, the frame lines and the tick strokes removed."""
    pad = spec.get("pad", 3)
    r0, r1 = fr["top"][1] + pad, fr["bottom"][0] - pad
    c0, c1 = fr["left"][1] + pad, fr["right"][0] - pad
    inner = np.zeros_like(m)
    inner[r0:r1, c0:c1] = m[r0:r1, c0:c1]
    tl = spec.get("tick_len", (20, 70))[1] + 4
    for c in spec.get("_xticks", []):
        inner[fr["bottom"][0] - tl:fr["bottom"][0], int(c) - 6:int(c) + 7] = False
    for r in spec.get("_yticks", []):
        inner[int(r) - 6:int(r) + 7, fr["left"][1]:fr["left"][1] + tl] = False
    for x0, y0, x1, y1 in spec.get("blank", []):
        inner[y0:y1, x0:x1] = False
    return inner, (r0, r1, c0, c1)


def _template(inner, proto):
    lab, _ = ndimage.label(inner, structure=np.ones((3, 3)))
    c, r = proto
    win = lab[r - 40:r + 40, c - 40:c + 40]
    ids, counts = np.unique(win[win > 0], return_counts=True)
    if len(ids) == 0:
        raise ValueError(f"no symbol found at the prototype position {proto}")
    k = ids[np.argmax(counts)]
    sl = ndimage.find_objects(lab)[k - 1]
    t = lab[sl] == k
    return t, sl


def _drawn(kind, w, h, stroke):
    """An open symbol drawn as the scan shows it: its outline `stroke` px thick in a w x h box."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float) + 0.5
    if kind == "square":
        inner = (xx > stroke) & (xx < w - stroke) & (yy > stroke) & (yy < h - stroke)
        return ~inner
    if kind == "circle":
        r = (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 0.5
        return (r <= 1.0) & (r >= 1.0 - 2.0 * stroke / (w + h) * 2)
    if kind == "triangle":  # apex up
        def inside(x, y, s):
            lo_ = s
            hi_ = h - s
            half = (y - lo_) / (hi_ - lo_) * (w / 2 - s * 1.7) if hi_ > lo_ else 0
            return (y >= lo_) & (y <= hi_) & (np.abs(x - w / 2) <= half)
        outer = (yy <= h) & (np.abs(xx - w / 2) <= yy / h * w / 2)
        return outer & ~inside(xx, yy, stroke)
    raise ValueError(kind)


def find_points(image, spec):
    """Centres (column, row) of the symbols like the prototype, each with its score and whether it overlaps."""
    m, fr, xa, ya = calibrate(image, spec)
    lo, hi = spec.get("tick_len", (20, 70))
    spec = dict(spec, _xticks=xa["marks"], _yticks=ya["marks"])
    inner, (r0, r1, c0, c1) = interior(m, fr, spec)
    if "shape" in spec:  # symbols that all touch a curve: the outline is drawn to the measured size
        s = spec["shape"]
        t = _drawn(s["kind"], int(s["w"]), int(s["h"]), float(s["stroke"]))
    else:
        t, sl = _template(inner, spec["proto"])
    th, tw = t.shape
    dil = spec.get("dil", 2)
    D = ndimage.binary_dilation(inner, iterations=dil)
    n_ink = float(t.sum())
    score = signal.fftconvolve(D.astype(float), t[::-1, ::-1].astype(float), mode="valid") / n_ink
    # score[i, j]: template's top-left corner at row i, column j
    min_score, min_new = spec.get("min_score", 0.75), spec.get("min_new", 0.2)
    peaks = (score >= min_score) & (score == ndimage.maximum_filter(score, size=5))
    cand = sorted(((float(score[i, j]), i, j) for i, j in zip(*np.nonzero(peaks))), reverse=True)
    used = np.zeros_like(inner)
    took = []
    sep = spec.get("min_sep", 0.2 * min(th, tw))  # two placements closer than this are one symbol
    # the symbols are white-filled: the inside of a symbol on top, or of one partly behind others, is mostly
    # paper; a placement on a solid knot of ink is not a symbol
    core = ndimage.binary_erosion(ndimage.binary_fill_holes(t), iterations=int(spec.get("core_in", 12)))
    for s, i, j in cand:
        if any(abs(i - p["i"]) < sep and abs(j - p["j"]) < sep for p in took):
            continue
        if core.any() and inner[i:i + th, j:j + tw][core].mean() > spec.get("max_inside", 0.4):
            continue
        win = used[i:i + th, j:j + tw]
        new = float((t & ~win).sum()) / n_ink
        if new < min_new:
            continue
        overl = new < 0.9
        used[i:i + th, j:j + tw] |= ndimage.binary_dilation(t, iterations=dil + 1)
        took.append({"col": j + tw / 2.0, "row": i + th / 2.0, "score": s, "new": new, "overlap": overl, "i": i, "j": j})
    # another kind of symbol in the same plot (`rival`): a placement where the rival's outline fits at least
    # as well is that symbol, not this one
    for rv in spec.get("rivals", []):
        tr = _drawn(rv["kind"], int(rv["w"]), int(rv["h"]), float(rv["stroke"]))
        rh, rw = tr.shape
        rs = signal.fftconvolve(D.astype(float), tr[::-1, ::-1].astype(float), mode="valid") / float(tr.sum())
        keep = []
        for p in took:
            i0, j0 = int(round(p["row"] - rh / 2.0)), int(round(p["col"] - rw / 2.0))
            win = rs[max(i0 - 8, 0):i0 + 9, max(j0 - 8, 0):j0 + 9]
            if win.size and win.max() >= p["score"] - spec.get("rival_margin", 0.0):
                continue
            keep.append(p)
        took = keep
    # placements the reader checked on the overlay and found to be the other kind of symbol (`not_here`,
    # pixel positions in the crop): dropped
    took = [p for p in took if not any(abs(p["col"] - c) <= 20 and abs(p["row"] - r) <= 20
                                       for c, r in spec.get("not_here", []))]
    # a symbol overlapped by one taken later is also marked
    for a in took:
        for b in took:
            if a is not b and abs(a["col"] - b["col"]) < 0.8 * tw and abs(a["row"] - b["row"]) < 0.8 * th:
                a["overlap"] = True
    return took, (xa, ya), (th, tw)


def read_points(image, at, spec):
    pts, (xa, ya), (th, tw) = find_points(image, spec)
    loc = spec.get("loc", 2.0)
    out = []
    for p in sorted(pts, key=lambda q: q["col"]):
        half = ya["misfit"] + loc + (0.25 * th if p["overlap"] else 0.0)
        x = B.to_val(xa, p["col"])
        y = B.to_val(ya, p["row"])
        a1, a2 = B.to_val(ya, p["row"] - half), B.to_val(ya, p["row"] + half)
        y, a1, a2 = _ytrans(spec, y, a1, a2)
        out.append({"x": x, "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [p["col"], p["row"]],
                    "px_lo": p["row"] - half, "px_hi": p["row"] + half,
                    "note": f"{'ambiguous: a partly hidden symbol in a cluster; ' if p['score'] < 0.9 else ''}"
                        f"symbol centre, template score {p['score']:.2f}, {p['new'] * 100:.0f}% of its ink its own"
                            f"{', overlaps another symbol' if p['overlap'] else ''}; symbol {tw}x{th} px; x misfit "
                            f"{xa['misfit']:.1f} px ({len(xa['marks'])} ticks), y misfit {ya['misfit']:.1f} px "
                            f"({len(ya['marks'])} ticks); x interval +-{B.to_val(xa, xa['misfit'] + loc) - B.to_val(xa, 0):.3g}"})
    return out


def _ytrans(spec, y, a1, a2):
    if spec.get("y_exp"):  # the axis is a natural log; the reading gives the number itself
        return float(np.exp(y)), float(np.exp(a1)), float(np.exp(a2))
    return y, a1, a2


def open_axes(m, spec):
    """For a plot drawn with only a left and a bottom axis line (Fig. 4): the column span of the left line
    (the longest dark vertical run in the left half) and the row span of the bottom line (the longest dark
    horizontal run in the lower half), with where each line starts and ends."""
    H, W = m.shape
    best_c = max(range(W // 2), key=lambda c: B._longest_run(m[:, c], gap=2)[0])
    lc = [c for c in range(max(best_c - 20, 0), best_c + 20)
          if B._longest_run(m[:, c], gap=2)[0] >= 0.8 * B._longest_run(m[:, best_c], gap=2)[0]]
    best_r = max(range(H // 2, H), key=lambda r: B._longest_run(m[r, :], gap=2)[0])
    br = [r for r in range(best_r - 20, min(best_r + 20, H))
          if B._longest_run(m[r, :], gap=2)[0] >= 0.8 * B._longest_run(m[best_r, :], gap=2)[0]]
    _, x_end0, x_end1 = B._longest_run(m[best_r, :], gap=2)
    _, y_end0, y_end1 = B._longest_run(m[:, best_c], gap=2)
    return {"left": (min(lc), max(lc)), "bottom": (min(br), max(br)), "x_span": (x_end0, x_end1),
            "y_span": (y_end0, y_end1)}


def _out_strokes(m, ax, which, lo, hi):
    """Tick strokes running outward: down from the bottom line (x), left from the left line (y)."""
    out = {}
    if which == "x":
        r0 = ax["bottom"][1] + 1
        for c in range(ax["x_span"][0] + 1, ax["x_span"][1]):
            n = 0
            while r0 + n < m.shape[0] and m[r0 + n, c] and n <= hi + 1:
                n += 1
            out[c] = n
    else:
        c0 = ax["left"][0] - 1
        for r in range(ax["y_span"][0], ax["y_span"][1]):
            n = 0
            while c0 - n >= 0 and m[r, c0 - n] and n <= hi + 1:
                n += 1
            out[r] = n
    good = [p for p, n in out.items() if lo <= n <= hi]
    res = [((g[0] + g[-1]) / 2.0 + 0.5, max(out[p] for p in g)) for g in B._groups(good) if len(g) <= 20]
    if not res:
        return []
    L = max(n for _, n in res)
    return [p for p, n in res if n >= 0.7 * L]


def read_histogram(image, at, spec):
    """Histogram bars on open axes: each drawn bar is a pair of vertical edges standing on the bottom line,
    of equal height, joined by a top stroke. Its value is the row of that stroke (centre), at the centre
    of the pair. A tick may be drawn on the bottom line under a label; the axes are calibrated from the
    outward tick strokes matched to the printed labels (`x`, `y`, top first), and `x_on_axis` / `y_on_axis`
    put a label where a line starts (the axis origin)."""
    m = B.dark(image, spec.get("thr", 128))
    ax = open_axes(m, spec)
    lo, hi = spec.get("tick_len", (12, 60))
    xa = B.fit_axis(_out_strokes(m, ax, "x", lo, hi), spec["x"])
    if "x_on_axis" in spec:  # the label printed under the left line: its centre is that value
        p = np.array(list(xa["marks"]) + [(ax["left"][0] + ax["left"][1]) / 2.0 + 0.5], float)
        v = np.array(list(spec["x"]) + [spec["x_on_axis"]], float)
        b, a = np.polyfit(v, p, 1)
        xa = {"a": a, "b": b, "misfit": max(float(np.max(np.abs(p - (a + b * v)))), 0.5), "marks": list(p)}
    ya = B.fit_axis(_out_strokes(m, ax, "y", lo, hi), spec["y"])
    base = ax["bottom"][0]
    # vertical edges standing on the bottom line
    runs = {}
    gap = spec.get("edge_gap", 60)  # scanned edges have dropouts, up to some tens of pixels
    for c in range(ax["left"][1] + 3, m.shape[1]):
        r, top, miss = base - 1, base, 0
        while r > 0 and miss <= gap:
            if m[r, c]:
                top, miss = r, 0
            else:
                miss += 1
            r -= 1
        n = base - top
        # an edge is mostly ink (a bar's white inside, bridged up to a low top stroke, is not)
        if n >= spec.get("edge", 16) and m[top:base, c].mean() >= spec.get("edge_ink", 0.75):
            runs[c] = n
    # edge groups bound the bins; the y axis line bounds the first
    ticks = _out_strokes(m, ax, "x", lo, hi)

    def is_tick(g):  # a tick mark drawn on into the plot (some are not found below the line), not a bar's edge
        return max(runs[c] for c in g) <= spec.get("tick_in", 30)

    groups = []
    for g in B._groups(sorted(runs)):
        g = list(g)
        if g[-1] - g[0] + 1 > spec.get("max_edge", 40):
            # the fitted curve lying along the bottom line joins columns into one wide group; a bar's edge in
            # it stands out as much taller than the rest
            med = float(np.median([runs[c] for c in g]))
            subs = [list(s) for s in B._groups([c for c in g if runs[c] >= 1.5 * med + 8])]
            groups += [s for s in subs if s[-1] - s[0] + 1 <= spec.get("max_edge", 40)]
        elif not is_tick(g):
            groups.append(g)
    groups = [list(range(ax["left"][0], ax["left"][1] + 1))] + groups
    if spec.get("debug"):
        print("edge groups", [(g[0], g[-1]) for g in B._groups(sorted(runs))])
    gaps = [(a, b) for a, b in zip(groups[:-1], groups[1:])]
    widths = np.array([b[0] - a[-1] for a, b in gaps], float)
    if not len(widths):
        return []
    wide = np.median(widths[widths >= np.percentile(widths, 50)])
    min_w = spec.get("min_width_frac", 0.6) * wide

    def stroke_rows(cs):
        """Rows (centres) of horizontal strokes across the columns cs: rows where at least `cover` of the
        columns are dark within +-3 rows; with each, its thickness."""
        sub = m[:base - 3, cs]
        near = ndimage.maximum_filter1d(sub.astype(np.uint8), size=7, axis=0).astype(bool)
        frac = near.mean(axis=1)
        own = sub.mean(axis=1)
        rows = np.where(frac >= spec.get("cover", 0.7))[0]
        out_ = []
        for g in B._groups(rows):
            # the stroke itself: rows of g where the columns are mostly dark
            core = [r for r in g if own[r] >= 0.5 * frac[r]]
            if not core:
                continue
            out_.append(((core[0] + core[-1]) / 2.0 + 0.5, core[-1] - core[0] + 1, float(frac[g].max())))
        return out_

    def edge_up_to(cols, r):
        """Whether one of these edge columns is mostly ink from row r down to the bottom line."""
        band = m[int(r) + 4:base, max(cols[0] - 4, 0):cols[-1] + 5].any(axis=1)  # the scan's edges lean a little
        return band.size > 0 and band.mean() >= spec.get("edge_ink", 0.75)

    stroke = spec.get("stroke", 6.0)
    # the bars stand on the bottom line; where the 0 tick does not sit on that line, the difference is
    # a calibration uncertainty of every bar
    base_c = (ax["bottom"][0] + ax["bottom"][1]) / 2.0 + 0.5
    zero_off = abs(B.to_px(ya, 0.0) - base_c)
    out = []
    for a, b in gaps:
        if b[0] - a[-1] < min_w:
            continue  # the space between two bars
        if b[0] - a[-1] > spec.get("max_width_frac", 1.5) * wide:
            continue  # empty bins: no bar is that wide
        span = b[0] - a[-1]
        cs = list(range(int(a[-1] + 0.1 * span), int(b[0] - 0.1 * span)))
        cands = [s for s in stroke_rows(cs) if s[0] < base - 8]
        if spec.get("debug"):
            print("bin", a[-1], b[0], [(round(s[0]), s[1], edge_up_to(a, s[0] + s[1] / 2.0), edge_up_to(b, s[0] + s[1] / 2.0)) for s in cands])
        cands = [s for s in cands if edge_up_to(a, s[0] + s[1] / 2.0) and edge_up_to(b, s[0] + s[1] / 2.0)]
        if not cands:
            continue

        def runs_on(s):  # a line that goes on past both edges is the fitted curve, not the bar's top
            r0_, r1_ = int(s[0] - s[1] / 2.0 - 4), int(s[0] + s[1] / 2.0 + 5)
            left = m[r0_:r1_, max(a[0] - 14, 0):a[0] - 4].any(axis=0).mean()
            right = m[r0_:r1_, b[-1] + 5:b[-1] + 15].any(axis=0).mean()
            return left >= 0.6 and right >= 0.6

        def ends_at(g, s):  # one of the edge's columns ends at the stroke (the axis line is no help here)
            return any(abs((base - runs[c]) - (s[0] - s[1] / 2.0)) <= 14 for c in g if c in runs)

        # a line running on past both edges is kept only where both edges end at it (a bar's top that the
        # curve touches); otherwise it is the fitted curve
        cands = [s for s in cands if s[1] >= spec.get("min_stroke", 4)]
        own_ = [s for s in cands if not runs_on(s)]
        cands = own_ or [s for s in cands if ends_at(a, s) and ends_at(b, s)]
        if not cands:
            continue
        top, th, frac = min(cands, key=lambda s: s[0])  # the highest stroke both edges reach: the bar's top
        th = min(th, 2 * stroke)
        half = 0.5 * th + ya["misfit"] + 1.0 + zero_off
        y = B.to_val(ya, top)
        y1, y2 = B.to_val(ya, top - half), B.to_val(ya, top + half)
        cc = (a[-1] + b[0]) / 2.0 + 0.5
        out.append({"x": B.to_val(xa, cc), "y": y, "lo": min(y1, y2), "hi": max(y1, y2), "px": [cc, top],
                    "px_lo": top - half, "px_hi": top + half,
                    "note": f"bar from {B.to_val(xa, a[-1]):.4g} to {B.to_val(xa, b[0]):.4g} (columns {a[-1]}-{b[0]}); "
                            f"top stroke at row {top:.0f}, {th:.0f} px thick, across {frac * 100:.0f}% of the inner "
                            f"columns; {len(cands)} stroke(s) both edges reach; the bottom line sits {zero_off:.0f} px "
                            f"off the 0 tick (added to the interval); x misfit {xa['misfit']:.1f} px "
                            f"({len(xa['marks'])} ticks), y misfit {ya['misfit']:.1f} px ({len(ya['marks'])} ticks)"})
    return sorted(out, key=lambda r: r["x"])


def top_left_axes(image, spec):
    """For a plot drawn with a left line and a top line only (Fig. 10: the position axis runs along the top,
    at zero energy). Ticks run inward: down from the top line (x), right from the left line (y). A broken
    y axis (Figs. 10B,C) is calibrated from the ticks below the break only: the stub names those labels."""
    m = B.dark(image, spec.get("thr", 128))
    H, W = m.shape
    best_c = max(range(W // 2), key=lambda c: B._longest_run(m[:, c], gap=2)[0])
    lc = [c for c in range(max(best_c - 20, 0), best_c + 20)
          if B._longest_run(m[:, c], gap=2)[0] >= 0.8 * B._longest_run(m[:, best_c], gap=2)[0]]
    best_r = max(range(H // 2), key=lambda r: B._longest_run(m[r, :], gap=2)[0])
    tr = [r for r in range(max(best_r - 20, 0), best_r + 20)
          if B._longest_run(m[r, :], gap=2)[0] >= 0.8 * B._longest_run(m[best_r, :], gap=2)[0]]
    left, top = (min(lc), max(lc)), (min(tr), max(tr))
    _, x0, x1 = B._longest_run(m[best_r, :], gap=2)
    _, y0, y1 = B._longest_run(m[:, best_c], gap=2)
    lo, hi = spec.get("tick_len", (12, 60))

    def strokes(which):
        out = {}
        if which == "x":
            for c in range(left[1] + 20, x1):
                n = 0
                while top[1] + 1 + n < H and m[top[1] + 1 + n, c] and n <= hi + 1:
                    n += 1
                out[c] = n
        else:
            for r in range(top[1] + 20, y1):
                n = 0
                while left[1] + 1 + n < W and m[r, left[1] + 1 + n] and n <= hi + 1:
                    n += 1
                out[r] = n
        good = [p for p, n in out.items() if lo <= n <= hi]
        res = [((g[0] + g[-1]) / 2.0 + 0.5, max(out[p] for p in g)) for g in B._groups(good) if len(g) <= 20]
        if not res:
            return []
        L = max(n for _, n in res)
        return [p for p, n in res if n >= 0.6 * L]

    xa = B.fit_axis(strokes("x"), spec["x"])
    ya = B.fit_axis(strokes("y"), spec["y"])
    return m, {"left": left, "top": top}, xa, ya


def read_dashed_line(image, at, spec):
    """A straight dashed line (the force tilt in Fig. 10): the dashes are the dark pieces lying within
    `band` px of the straight line through two seed points the stub gives (the line's two ends, picked on
    the image); a straight line is fitted through all their dark pixels, and its value is read at each x.
    Interval (95%): twice the rms scatter of the dash pixels about the line, the y misfit and one pixel,
    plus the slope times the x misfit."""
    m, ax, xa, ya = top_left_axes(image, spec)
    (c0, r0), (c1, r1) = spec["ends"]
    band = spec.get("band", 18)
    rows, cols = np.nonzero(m)
    sel = (cols >= min(c0, c1)) & (cols <= max(c0, c1))
    rows, cols = rows[sel].astype(float), cols[sel].astype(float)
    s0 = (r1 - r0) / float(c1 - c0)
    d = np.abs(rows - (r0 + s0 * (cols - c0))) / np.sqrt(1 + s0 * s0)
    near = d <= band
    lab, n = ndimage.label(m)
    ids = set(lab[rows[near].astype(int), cols[near].astype(int)].tolist())
    keep = np.isin(lab[rows.astype(int), cols.astype(int)], list(ids - {0})) & near
    cs, rs = cols[keep] + 0.5, rows[keep] + 0.5
    s, i0 = np.polyfit(cs, rs, 1)
    rms = float(np.sqrt(np.mean((rs - (s * cs + i0)) ** 2)))
    out = []
    for x in at:
        col = float(B.to_px(xa, float(x)))
        if not (min(c0, c1) - 5 <= col <= max(c0, c1) + 5):
            out.append({"x": float(x), "y": None, "note": "outside the dashed line's extent"})
            continue
        row = s * col + i0
        half = 2 * rms + ya["misfit"] + 1.0 + abs(s) * xa["misfit"]
        y = B.to_val(ya, row)
        a1, a2 = B.to_val(ya, row - half), B.to_val(ya, row + half)
        out.append({"x": float(x), "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [col, row],
                    "px_lo": row - half, "px_hi": row + half,
                    "note": f"line fitted through {len(ids - {0})} dashes ({int(keep.sum())} px), slope {s:.3f} px/px, "
                            f"rms {rms:.1f} px; x misfit {xa['misfit']:.1f} px ({len(xa['marks'])} ticks), "
                            f"y misfit {ya['misfit']:.1f} px ({len(ya['marks'])} ticks)"})
    return out


def find_arrow(image, spec):
    """The column of a thin vertical stroke at least `min_len` px long inside the frame (the arrow's shaft)."""
    m, fr, xa, ya = calibrate(image, spec)
    spec = dict(spec, _xticks=xa["marks"], _yticks=ya["marks"])
    inner, (r0, r1, c0, c1) = interior(m, fr, spec)
    best = None
    for c in range(c0 + 20, c1 - 20):
        n, s, e = B._longest_run(inner[:, c], gap=1)
        if n >= spec.get("min_len", 80) and e >= fr["bottom"][0] - spec.get("foot", 120):  # it stands near the bottom line
            # a shaft: thin; the columns 8 px either side are light along it
            mid = int(s + 0.8 * (e - s))  # below the head
            if not (inner[mid, max(c - 14, 0)] or inner[mid, min(c + 14, inner.shape[1] - 1)]):
                if best is None or n > best[0]:
                    best = (n, c, s, e)
    if best is None:
        return None, (xa, ya)
    n, c, s, e = best
    cols = [cc for cc in range(c - 10, c + 11) if B._longest_run(inner[s + 20:e, cc], gap=1)[0] >= 0.8 * (e - s - 20)]
    return {"col": (min(cols) + max(cols)) / 2.0 + 0.5, "width": max(cols) - min(cols) + 1, "top": s, "bottom": e}, (xa, ya)


def read_arrow(image, at, spec):
    """One value: the horizontal-axis value marked by the arrow, given for each `at` (which names what it marks)."""
    a, (xa, ya) = find_arrow(image, spec)
    if a is None:
        return [{"x": float(v), "y": None, "note": "no arrow found"} for v in at]
    half = 0.5 * a["width"] + xa["misfit"] + 1.0
    v = B.to_val(xa, a["col"])
    lo, hi = B.to_val(xa, a["col"] - half), B.to_val(xa, a["col"] + half)
    if spec.get("y_exp"):
        v, lo, hi = float(np.exp(v)), float(np.exp(lo)), float(np.exp(hi))
    return [{"x": float(t), "y": v, "lo": lo, "hi": hi, "px": [a["col"], (a["top"] + a["bottom"]) / 2.0],
             "note": f"arrow shaft at column {a['col']:.1f} ({a['width']} px wide, rows {a['top']}-{a['bottom']}); "
                     f"horizontal axis value {B.to_val(xa, a['col']):.3f} (ln rf), +-{B.to_val(xa, a['col'] + half) - B.to_val(xa, a['col']):.3f}; "
                     f"x misfit {xa['misfit']:.1f} px ({len(xa['marks'])} ticks)"} for t in at]
