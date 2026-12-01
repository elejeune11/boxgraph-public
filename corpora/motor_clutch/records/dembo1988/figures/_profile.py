"""Shared reading code for Figs. 5(a-c) and 6 (pp. 17-18): steady-state profiles against non-dimensional arc
length; filled squares mark Y hat (gap), filled circles T hat (tension), filled triangles A_b hat (bond density),
each on its smooth curve.

Calibration (see _lib.py): y ticks point right from the left axis, x ticks up from the bottom axis; each printed
label is matched to the detected tick nearest its approximate place on the rendered crop; a straight line is
fitted, and its largest misfit widens every interval.

Symbols: filled_blobs (_lib.py) finds the cores of filled symbols (ink thicker than the curves). Around each
core, the ink is opened with a disk wider than the curves (which removes them) and the piece holding the core is
measured. The kind is the ideal filled square, disk or triangle that overlaps the piece best (see symbols()); a
symbol that fits no kind clearly, or a piece much larger than the typical symbol of its
kind (two symbols overlapping), is left out: these panels give fewer values than they have symbols. Each symbol's value is the centre of its bounding box (for a triangle, the
centroid, a third of the way up from its base); interval: a quarter of its height + 2 px + misfit.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

CLASSES = ("square", "circle", "triangle")


def setup(image, xlab, ylab, tick_min=25):
    ink = L.ink_of(image)
    return ink, L.calibrate(ink, xlab=xlab, ylab=ylab, tick_min=tick_min)


def symbols(ink, A, exclude=(), core_frac=0.55, scale=1.0):
    """scale: the rendering's dpi over 900 (the size thresholds below are for 900 dpi)."""
    cores, rmax = L.filled_blobs(ink, A, core_frac=core_frac)
    t = L.line_thickness(L.curve_mask(ink, A, margin=30))
    rad = int(np.ceil(t / 2 + 2))
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    disk = xx ** 2 + yy ** 2 <= rad ** 2
    R = int(2.2 * rmax) + 2
    out = []
    for c, r, v in cores:
        if any(a <= c < cc and b <= r < d for a, b, cc, d in exclude):
            continue
        r0, c0 = int(r) - R, int(c) - R
        win = ink[max(r0, 0): int(r) + R + 1, max(c0, 0): int(c) + R + 1]
        op = ndi.binary_opening(win, structure=disk)
        lab, n = ndi.label(op)
        k = lab[int(r) - max(r0, 0), int(c) - max(c0, 0)]
        if k == 0:
            continue
        piece = lab == k
        rows, cols = np.nonzero(piece)
        h, w = rows.max() - rows.min() + 1, cols.max() - cols.min() + 1
        fill = len(rows) / float(h * w)
        box = piece[rows.min(): rows.max() + 1, cols.min(): cols.max() + 1]
        widths = box.sum(axis=1).astype(float)
        q = max(h // 4, 1)
        taper = widths[:q].mean() / max(widths[-q:].mean(), 1.0)  # a triangle (apex up) is narrow on top
        base = widths[-max(h // 6, 1):].mean() / max(widths.max(), 1.0)  # ...and as wide at its base as anywhere
        cq = max(min(h, w) // 5, 1)
        corners = np.mean([box[:cq, :cq].mean(), box[:cq, -cq:].mean(), box[-cq:, :cq].mean(), box[-cq:, -cq:].mean()])
        # the kind: overlap (intersection over union) of the piece with an ideal filled square (side 48 px at
        # 900 dpi), disk (diameter 42) and apex-up triangle (base 42, height 35), each placed on the core (the
        # centre of a square or disk, the incentre of a triangle), the sizes being those of the symbols on these
        # pages. A square or disk must fit clearly better than the other shapes; a triangle (whose overlap with
        # the disk is close to its own) must also have a small core (inscribed radius v) and be narrow on top.
        pr, pc = int(r) - max(r0, 0), int(c) - max(c0, 0)
        dy, dx = np.mgrid[: piece.shape[0], : piece.shape[1]]
        dy, dx = dy - pr, dx - pc
        s_ = scale
        tmpl = {"square": (np.abs(dx) <= 24 * s_) & (np.abs(dy) <= 24 * s_),
                "circle": dx ** 2 + dy ** 2 <= (21 * s_) ** 2,
                "triangle": (dy >= -23.3 * s_) & (dy <= 11.7 * s_) & (np.abs(dx) <= (dy + 23.3 * s_) / 35.0 * 21 * s_)}
        iou = {k_: float((piece & m).sum()) / float((piece | m).sum()) for k_, m in tmpl.items()}
        sq, ci, tr = iou["square"], iou["circle"], iou["triangle"]
        if sq >= 0.72 and sq - ci >= 0.06:
            kind = "square"
        elif ci >= 0.75 and ci - sq >= 0.1 and ci - tr >= 0.1:
            kind = "circle"
        elif tr >= 0.68 and ci <= 0.74 and v < 15.5 * scale and taper < 0.65:
            kind = "triangle"  # small core, narrow on top: a triangle (a disk the curves cut into is not)
        else:
            kind = None
        cy = (rows.min() + rows.max()) / 2.0 if kind != "triangle" else rows.mean()
        key = (int(cols.mean() + max(c0, 0)), int(cy + max(r0, 0)))
        if any((int(s["col"]), int(s["row"])) == key for s in out):  # two cores in one symbol
            continue
        out.append(dict(kind=kind, col=float(cols.mean() + max(c0, 0)), row=float(cy + max(r0, 0)),
                        h=int(h), w=int(w), fill=fill, taper=taper, corners=corners, r_in=float(v), base=base,
                        iou=iou))
    for name in CLASSES:  # drop merged symbols: much bigger than the median of their kind
        mine = [s for s in out if s["kind"] == name]
        if mine:
            mh = np.median([s["h"] for s in mine])
            mw = np.median([s["w"] for s in mine])
            for s in mine:
                if s["h"] > 1.35 * mh or s["w"] > 1.35 * mw:
                    s["kind"] = None
    return out


def read(image, xlab, ylab, kind, exclude=(), xmin=None, xmax=None, tick_min=25, scale=1.0):
    ink, A = setup(image, xlab, ylab, tick_min)
    out = []
    for s in sorted(symbols(ink, A, exclude, scale=scale), key=lambda s: s["col"]):
        if s["kind"] != kind:
            continue
        x = A.x(s["col"])
        if (xmin is not None and x < xmin) or (xmax is not None and x > xmax):
            continue
        y = A.y(s["row"])
        d = abs(A.by) * (0.25 * s["h"] + 2 + A.my)
        out.append({"x": float(x), "y": float(y), "lo": float(y - d), "hi": float(y + d),
                    "px": [s["col"], s["row"]], "px_lo": s["row"] + 0.25 * s["h"] + 2,
                    "px_hi": s["row"] - 0.25 * s["h"] - 2,
                    "note": f"filled {kind} (fill {s['fill']:.2f}, {s['w']}x{s['h']} px); misfit x {A.mx:.2f} px, y {A.my:.2f} px"})
    return out
