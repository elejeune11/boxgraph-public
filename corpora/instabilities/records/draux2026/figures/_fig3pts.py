"""Fig. 3 (PDF p. 4): the measured markers of panels (a) and (b), on the rescaled axes.

Calibration: as for the theory curves (_fig3.py, _draux.py): the long ticks and frame sides
matched to the printed decade labels, log10 fits; the rms misfit widens every interval.

Markers. Every marker has a saturated fill (its colour encodes h) inside a black outline. The fill
pixels are those whose RGB spread (max - min) exceeds 50, minus the light-blue theory line
(within 45 of its legend colour), opened by a 3 px disc to drop anti-aliased slivers; in (a) only
rows below the grey dashed line at 10^0 are used (the colour bar lies above it). Each connected
fill blob is one visible marker or a visible piece of a partly hidden one.

Shapes are told apart by templates taken from the image itself: the cross template is the
median-area blob among blobs of cross proportions (fill fraction of the bounding box 0.55-0.65,
square, no hole), the disc template the same among blobs with fill fraction above 0.74; a blob
with a light hole is a ring (circular impacted), located by the centre of its filled bounding
box. For every other blob both templates are slid over it (FFT correlation); the score of a
placement is the blob pixels it covers minus twice the template pixels that land on visible
background (white or the theory line: a marker there would have hidden it), minus the blob pixels
that fall in a 5 px band around the template (the marker's own black outline, where its own fill
cannot show: this tells a disc's crescent from a cross's arm); pixels of outlines
or other markers are neutral, since they may hide the marker. The blob takes the shape and place
with the best score per template pixel; blob pieces of one colour whose best centres lie within
a quarter of a marker of each other are merged and matched again. A marker is read only if its
visible fill covers at least a set fraction of the template at its best place (20% for the sparse
panel (a); 50% for the crosses of the dense panel (b), whose smaller pieces cannot be placed
apart from their neighbours). The interval is the spread of placements scoring within 3% of the template area of the
best one, plus 3 px, plus twice the axis rms.

The red triangle (Box et al., ref. 39) is the red fill blob right of V/Vc = 10 (the legend's
triangle lies left of it); its point is the centre of the fill's bounding box, the marker path's
centre, +-5 px for the outline's unequal inset at the apex. Its error bar: the caps are the rows,
above the centre and below the triangle's base outline, where black pixels (max RGB < 45), or the
triangle's own fill drawn over them, fill at least 90% of the cap span (the bar's width, 0.8 of
the triangle's fill width) and both outer thirds are black.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve


def _load(name):
    spec = importlib.util.spec_from_file_location("draux2026_" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BLUE = (104, 168, 216)
RED = (233, 57, 43)


def _disc(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (yy ** 2 + xx ** 2) <= r * r


def _setup(image, panel):
    D = _load("_draux")
    F3 = _load("_fig3")
    dk = D.dark(image)
    fr = D.frame(dk)
    top, bottom, left, right = fr
    xa, ya = F3._cal(D, dk, fr, panel)
    img = image[..., :3].astype(int)
    sat = (img.max(2) - img.min(2)) > 50
    theory = D.colour_mask(image, BLUE, 45)
    inside = np.zeros(sat.shape, bool)
    r0 = top + 8
    if panel == "a":
        r0 = int(ya.px(1.0)) + 8
    inside[r0:bottom - 8, left + 8:right - 8] = True
    fill = ndi.binary_opening(sat & ~theory & inside, structure=_disc(3))
    light = (img.min(2) > 200) & ((img.max(2) - img.min(2)) < 40)
    background = (light | theory) & inside
    return D, img, xa, ya, fill, background


def _components(fill):
    lab, n = ndi.label(fill)
    comps = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        sub = lab[sl] == i + 1
        area = int(sub.sum())
        if area < 150:
            continue
        holes = int(ndi.binary_fill_holes(sub).sum()) - area
        h, w = sub.shape
        comps.append({"sl": sl, "mask": sub, "area": area, "holes": holes, "w": w, "h": h,
                      "frac": area / float(w * h)})
    return comps


def _template(comps, lo, hi):
    cand = [c for c in comps if lo <= c["frac"] <= hi and c["holes"] == 0
            and abs(c["w"] - c["h"]) <= 3 and c["w"] >= 40]
    if not cand:
        raise RuntimeError(f"no clean blob with fill fraction {lo}-{hi} for a template")
    cand.sort(key=lambda c: c["area"])
    return cand[len(cand) // 2]["mask"].astype(float)


def _match(pix, img_shape, background, T, colour_ok):
    """Best placement of template T over the blob pixels `pix` (list of (r, c))."""
    rr = np.array([p[0] for p in pix])
    cc = np.array([p[1] for p in pix])
    th, tw = T.shape
    r0, r1 = max(rr.min() - th, 0), min(rr.max() + th + 1, img_shape[0])
    c0, c1 = max(cc.min() - tw, 0), min(cc.max() + tw + 1, img_shape[1])
    blob = np.zeros((r1 - r0, c1 - c0))
    blob[rr - r0, cc - c0] = 1.0
    bg = background[r0:r1, c0:c1].astype(float)
    # the marker's own outline: a band around its fill, where its own fill cannot be seen
    ring = ndi.binary_dilation(np.pad(T > 0, 6), iterations=5) & ~np.pad(T > 0, 6)
    Tf = T[::-1, ::-1]
    cover = fftconvolve(blob, Tf, mode="same")
    onbg = fftconvolve(bg, Tf, mode="same")
    onring = fftconvolve(blob, ring[::-1, ::-1].astype(float), mode="same")
    score = cover - 2.0 * onbg - 1.0 * onring
    # only placements whose template centre lies within the blob's bounding box (+ half a marker)
    valid = np.zeros_like(score, bool)
    valid[max(rr.min() - r0 - th // 2, 0):rr.max() - r0 + th // 2 + 1,
          max(cc.min() - c0 - tw // 2, 0):cc.max() - c0 + tw // 2 + 1] = True
    score[~valid] = -1e9
    k = np.unravel_index(np.argmax(score), score.shape)
    best = score[k]
    near = np.argwhere(score >= best - 0.03 * T.sum())
    # centre of the template at the best placement ("same" mode: index is the centre of T)
    oy, ox = (th - 1) / 2.0 - th // 2, (tw - 1) / 2.0 - tw // 2
    row, col = k[0] + r0 + oy, k[1] + c0 + ox
    spread_r = float(np.abs(near[:, 0] - k[0]).max())
    spread_c = float(np.abs(near[:, 1] - k[1]).max())
    return {"row": row, "col": col, "score": float(best) / T.sum(), "cover": float(cover[k]) / len(pix),
            "visible": float(cover[k]) / T.sum(), "sr": spread_r, "sc": spread_c}


def _markers(image, panel):
    D, img, xa, ya, fill, background = _setup(image, panel)
    comps = _components(fill)
    tx = _template(comps, 0.55, 0.65)
    td = _template(comps, 0.74, 0.85)
    size = 0.5 * (tx.shape[0] + td.shape[0])
    found = []
    pieces = []
    for c in comps:
        sl = c["sl"]
        rr, cc = np.nonzero(c["mask"])
        pix = list(zip(rr + sl[0].start, cc + sl[1].start))
        colour = img[sl][c["mask"]].mean(0)
        if c["holes"] > 0.15 * c["area"]:
            f = ndi.binary_fill_holes(c["mask"])
            fr_, fc_ = np.nonzero(f)
            found.append({"kind": "ring", "row": sl[0].start + (fr_.min() + fr_.max()) / 2.0,
                          "col": sl[1].start + (fc_.min() + fc_.max()) / 2.0, "sr": 0.0, "sc": 0.0,
                          "visible": 1.0, "colour": colour, "note": "ring, centre of its bounding box"})
            continue
        if np.sqrt(((colour - np.array(RED)) ** 2).sum()) < 60:
            continue  # the triangle, read separately
        pieces.append({"pix": pix, "colour": colour})
    # match each piece, then merge pieces of one colour whose best centres agree
    for p in pieces:
        mx = _match(p["pix"], img.shape[:2], background, tx, None)
        md = _match(p["pix"], img.shape[:2], background, td, None)
        p["m"], p["kind"] = (mx, "cross") if mx["score"] >= md["score"] else (md, "disc")
    merged = []
    used = set()
    for i, p in enumerate(pieces):
        if i in used:
            continue
        group = [i]
        for j in range(i + 1, len(pieces)):
            q = pieces[j]
            if j in used or q["kind"] != p["kind"]:
                continue
            if np.sqrt(((q["colour"] - p["colour"]) ** 2).sum()) > 40:
                continue
            if np.hypot(q["m"]["row"] - p["m"]["row"], q["m"]["col"] - p["m"]["col"]) < 0.25 * size:
                group.append(j)
        used.update(group)
        if len(group) > 1:
            pix = [px for g in group for px in pieces[g]["pix"]]
            T = tx if p["kind"] == "cross" else td
            m = _match(pix, img.shape[:2], background, T, None)
            merged.append({"kind": p["kind"], "m": m, "colour": p["colour"], "n": len(group)})
        else:
            merged.append({"kind": p["kind"], "m": p["m"], "colour": p["colour"], "n": 1})
    for g in merged:
        m = g["m"]
        if m["visible"] < 0.2:
            continue
        found.append({"kind": g["kind"], "row": m["row"], "col": m["col"], "sr": m["sr"], "sc": m["sc"],
                      "visible": m["visible"], "colour": g["colour"],
                      "note": f"{g['kind']}, template match, {100 * m['visible']:.0f}% of the marker visible"
                              + (f", {g['n']} pieces" if g["n"] > 1 else "")})
    return D, xa, ya, found, img


def _out(D, xa, ya, pts):
    out = []
    for p in pts:
        dy = p["sr"] + 3 + 2 * ya.rms_px
        dx = p["sc"] + 3 + 2 * xa.rms_px
        row, col = p["row"], p["col"]
        lo, hi = sorted([ya.val(row + dy), ya.val(row - dy)])
        out.append({"x": xa.val(col), "y": ya.val(row), "lo": lo, "hi": hi, "px": [col, row],
                    "px_lo": row - dy, "px_hi": row + dy,
                    "note": p["note"] + f"; x +-{dx:.0f} px; axis rms x {xa.rms_px:.1f}, y {ya.rms_px:.1f} px"})
    out.sort(key=lambda r: r["x"])
    return out


def read_markers(image, at, panel, kind, min_visible=0.2):
    D, xa, ya, found, img = _markers(image, panel)
    return _out(D, xa, ya, [p for p in found if p["kind"] == kind and p["visible"] >= min_visible])


def read_box(image, at):
    D, img, xa, ya, fill, background = _setup(image, "a")
    red = D.colour_mask(image, RED, 60) & fill
    lab, n = ndi.label(red)
    best = None
    for i, sl in enumerate(ndi.find_objects(lab)):
        sub = lab[sl] == i + 1
        col = (sl[1].start + sl[1].stop - 1) / 2.0
        if sub.sum() < 500 or xa.val(col) < 10:
            continue
        if best is None or sub.sum() > best[1]:
            best = (sl, int(sub.sum()))
    if best is None:
        raise RuntimeError("Box et al. triangle not found")
    sl = best[0]
    top, base = sl[0].start, sl[0].stop - 1
    c = (sl[1].start + sl[1].stop - 1) / 2.0
    row = (top + base) / 2.0
    width = sl[1].stop - sl[1].start
    half = int(0.4 * width)
    black = img.max(2) < 45
    redm = D.colour_mask(image, RED, 60)
    ci = int(round(c))

    def capped(r):
        span = slice(ci - half, ci + half + 1)
        ok = (black[r, span] | redm[r, span]).mean() >= 0.9
        third = max(half // 3, 3)
        outer = black[r, ci - half:ci - half + third].mean() >= 0.9 and black[r, ci + half - third + 1:ci + half + 1].mean() >= 0.9
        return ok and outer

    up = [r for r in range(int(row), int(row) - 120, -1) if capped(r)]
    down = [r for r in range(base + 9, base + 120) if capped(r)]
    if not up or not down:
        raise RuntimeError(f"error-bar caps not found: up {up} down {down}")
    g_up = D.groups(sorted(up))[-1]          # the cap nearest the centre above it
    g_dn = D.groups(sorted(down))[0]         # the first cap below the base
    r_up = (g_up[0] + g_up[-1]) / 2.0
    r_dn = (g_dn[0] + g_dn[-1]) / 2.0
    e_up = (g_up[-1] - g_up[0]) / 2.0 + 2 + 2 * ya.rms_px
    e_dn = (g_dn[-1] - g_dn[0]) / 2.0 + 2 + 2 * ya.rms_px
    dy = 5 + 2 * ya.rms_px
    lo, hi = sorted([ya.val(row + dy), ya.val(row - dy)])
    return [{"x": xa.val(c), "y": ya.val(row), "lo": lo, "hi": hi, "px": [c, row],
             "px_lo": row - dy, "px_hi": row + dy,
             "bar_lo": ya.val(r_dn), "bar_hi": ya.val(r_up),
             "bar_lo_outer": ya.val(r_dn + e_dn), "bar_hi_outer": ya.val(r_up - e_up),
             "note": f"triangle centre (bbox of the red fill); caps at rows {r_up:.0f} and {r_dn:.0f} px; "
                     f"axis rms x {xa.rms_px:.1f}, y {ya.rms_px:.1f} px"}]
