"""Shared reading code for the numerical wavelength 'staircases' of Figs. 4(d), 10 and 11.

The simulation's lambda(t) is drawn as many overlapping circles of one colour: a constant level
forms a thick horizontal bar, an isolated time a single circle. The colour mask is opened with a
square a little smaller than a circle, which removes the thin curves and inset profiles of the same
colour and keeps the bars and circles. Each connected blob that remains is one level:
- y is the middle of the blob's rows (the circle centre line); the 95% interval is that middle
  +- (a quarter of the blob height + calibration misfit + 1 px), as for _common.markers;
- x is the middle of the blob's columns: the middle of a plateau, where the simulation holds that
  level, or the time of a single circle. A plateau's x is therefore a choice of where to sample it,
  not a printed time.
Open circles (Figs. 10, 11) are drawn as rings; their interiors are filled before opening.
Blobs in `exclude` boxes (fractions of the plot box) are left out (legends). A blob cut in two by a
curve drawn over it gives two readings of the same level."""
import numpy as np
from scipy import ndimage


def thin_line(mask, size, grow=4):
    """The thin curve of a colour: the mask without its thick parts (bars, filled circles), which
    an opening with a `size` square keeps, widened by `grow` px; ring outlines are thinner than
    the opening and stay, so the caller reads only where the curve is clear of circles."""
    thick = ndimage.binary_opening(mask, structure=np.ones((size, size), bool))
    thick = ndimage.binary_dilation(thick, iterations=grow)
    return mask & ~thick


def staircase(image, cal, mask, size, exclude=(), fill=False, min_area=0, note="", split_tall=False):
    """split_tall: a blob more than 1.4 times as high as a level is a stack of open circles
    drawn on top of each other (consecutive levels at nearly the same time); it is read
    through its holes, one point per hole (the inside of each ring), centre = hole centre,
    interval = +- (half a circle height + misfit + 1 px)."""
    c0, r0, c1, r1 = cal.box
    m = np.zeros_like(mask)
    m[r0 + 4:r1 - 4, c0 + 4:c1 - 4] = mask[r0 + 4:r1 - 4, c0 + 4:c1 - 4]
    holes = None
    if fill:
        m = ndimage.binary_closing(m, structure=np.ones((3, 3), bool))
        filled = ndimage.binary_fill_holes(m)
        holes = filled & ~m
        m = filled
    m = ndimage.binary_opening(m, structure=np.ones((size, size), bool))
    lab, n = ndimage.label(m)
    blobs = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if len(rr) < min_area:
            continue
        c = (cc.min() + cc.max() + 1) / 2
        r = (rr.min() + rr.max() + 1) / 2
        fx, fy = (c - c0) / (c1 - c0), (r - r0) / (r1 - r0)
        if any(a <= fx <= b and e <= fy <= f for a, e, b, f in exclude):
            continue
        blobs.append((rr, cc, r, c))
    if not blobs:
        return []
    # a blob much lower than a whole circle is a level partly hidden under a curve: its centre may
    # be anywhere within half a whole circle's height of the visible part
    heights = sorted(b[0].max() - b[0].min() + 1 for b in blobs)
    full_h = heights[len(heights) // 2] if split_tall else heights[-1]
    out = []
    hl = ndimage.label(holes)[0] if (split_tall and holes is not None) else None
    for rr, cc, r, c in blobs:
        hgt = rr.max() - rr.min() + 1
        wid = cc.max() - cc.min() + 1
        if split_tall and hgt > 1.4 * full_h and wid < 3 * full_h:
            ids = sorted(set(hl[rr, cc].tolist()) - {0})
            insides = []
            for k in ids:
                hr, hc = np.nonzero(hl == k)
                if len(hr) < 0.1 * full_h * full_h:
                    continue  # a gap between rings, not the inside of one
                insides.append((hr, hc))
            # a line drawn through a ring splits its inside in two: parts whose middles are
            # within a third of a circle in height are one ring
            insides.sort(key=lambda t: (t[0].min() + t[0].max()) / 2)
            merged = []
            for hr, hc in insides:
                mid = (hr.min() + hr.max()) / 2
                if merged and abs(mid - (merged[-1][0].min() + merged[-1][0].max()) / 2) < full_h / 3:
                    merged[-1] = (np.concatenate([merged[-1][0], hr]), np.concatenate([merged[-1][1], hc]))
                else:
                    merged.append((hr, hc))
            for hr, hc in merged:
                # y from the inside of the ring; x from the columns of the stack in that ring's rows
                # (the inside of an overlapped ring is a crescent off its centre)
                yr = (hr.min() + hr.max() + 1) / 2
                band = cc[(rr >= hr.min()) & (rr <= hr.max())]
                xc = (band.min() + band.max() + 1) / 2
                pad = cal.my + 1.0 + 0.5 * full_h
                ya, yb = cal.yv(yr - pad), cal.yv(yr + pad)
                out.append({"x": float(cal.xv(xc)), "y": float(cal.yv(yr)), "lo": float(min(ya, yb)),
                            "hi": float(max(ya, yb)), "px": [float(xc), float(yr)],
                            "px_lo": float(yr - pad), "px_hi": float(yr + pad),
                            "note": f"{note}one ring of a stack of open circles, read at the centre of its "
                                    f"inside ({len(hr)} px); {cal.note()}"})
            continue
        hidden = hgt < 0.8 * full_h
        pad = cal.my + 1.0 + (0.5 * full_h if hidden else 0.25 * hgt)
        if hidden:
            note_h = "partly hidden; "
        else:
            note_h = ""
        ya, yb = cal.yv(r - pad), cal.yv(r + pad)
        out.append({"x": float(cal.xv(c)), "y": float(cal.yv(r)), "lo": float(min(ya, yb)),
                    "hi": float(max(ya, yb)), "px": [float(c), float(r)],
                    "px_lo": float(r - pad), "px_hi": float(r + pad),
                    "note": f"{note}{note_h}level of {cc.max() - cc.min() + 1} px width, {hgt} px height; "
                            f"x = middle of the level; {cal.note()}"})
    return sorted(out, key=lambda t: (t["x"], t["y"]))
