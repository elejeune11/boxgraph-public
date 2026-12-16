"""Box plots of SI Figs. 6 and 8 (pp. 22, 25): explained variance per GLIF level, three boxes
per level (blue: excitatory, black: all, red: inhibitory). The panel is an embedded raster
(slightly blurred at 900 dpi). Each box is an outlined rectangle from the first to the third
quartile with a horizontal median line; dashed whiskers end in short caps at the 5% and 95%
quantiles (SI Fig. 8 caption); outliers are dots.

Calibration, from the image only:
- the black frame (longest black columns in each half, longest black row in the lower half);
- y: the inward tick marks on the left frame line are matched in order to the printed labels
  between the ends (0, 20, 40, 60, 80); the top frame line carries the label 100 and the bottom
  one the label -20 (the labels sit at the frame corners); a straight line is fitted and its
  misfit widens every interval;
- x: the boxes of one colour, left to right, are GLIF levels 1-5.

Reading a box (one colour mask, tolerance 110 for the blurred raster; black: max channel < 100):
- per row, runs of the mask; the box width W is the longest run length found (a box edge);
- runs at least 0.8 W long are box lines; they are clustered by their centre column into
  boxes (sorted left to right) and, within a box, consecutive rows into lines: the first line
  is the third quartile, the last the first quartile, the inner one the median (with only two
  lines the median lies on an edge and is not read);
- caps are rows with ink on both sides of the box centre between 0.2 W and 0.35 W from it and
  none just beyond 0.45 W (outlier dots, black-outlined and about 0.3 W wide, sit on the caps and
  break them into pieces, but do not reach 0.2 W from the centre); consecutive rows form a cap;
  the one nearest the box above is the 95% quantile and below the 5% quantile;
- the value is the centre of the line's rows; the 95% interval is half its thickness plus one
  pixel plus the calibration misfit.
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

COLORS = {"blue": (0, 0, 255), "black": "black", "red": (255, 0, 0)}


def calibrate(image, inner_labels=("0", "20", "40", "60", "80"), top="100", bottom="-20", frame_thr=100):
    blk = L.mask_black(image, frame_thr)  # SI Fig. 11 has a gray frame: 170
    H, W = blk.shape
    la = L.vaxis(blk, (0, W // 2), pick="first")
    ra = L.vaxis(blk, (W // 2, W), pick="last")
    ba = L.haxis(blk, (H // 2, H), pick="last")
    r0, r1 = la["rows"]
    ticks = sorted(r for r, _ in la["in"] if r0 + 15 < r < ba["r0"] - 15)
    if len(ticks) > len(inner_labels):
        ticks = L.D.regular_ticks(ticks)
    if len(ticks) != len(inner_labels):
        raise L.D.CalibrationError(f"left-frame ticks {ticks}, expected {len(inner_labels)}")
    marks = list(zip(ticks, [float(v) for v in inner_labels[::-1]]))
    marks += [(r0 + la["width"] / 2.0 - 0.5, float(top)), (ba["row"], float(bottom))]
    y_axis = L.D.Axis("linear", marks)
    box = (la["c1"] + 2, r0 + 4, ra["c0"] - 2, ba["r0"] - 2)
    return y_axis, box


def _mask(image, color):
    if isinstance(color, tuple):  # a named line colour of SI Figs. 9-10: tight tolerance
        return L.mask_color(image, color, 25)
    c = COLORS[color]
    return L.mask_black(image, 100) if c == "black" else L.mask_color(image, c, 110)


def find_boxes(image, color, box):
    m = _mask(image, color)
    c0, r0, c1, r1 = box
    runs = []  # (row, a, b)
    for r in range(r0, r1):
        idx = np.where(m[r, c0:c1])[0] + c0
        for a, b in L._groups(idx.tolist(), gap=1):
            runs.append((r, a, b))
    if not runs:
        return [], m, 0
    lens = np.array([b - a + 1 for _, a, b in runs])
    W = float(np.percentile(lens, 99.5))
    big = [(r, a, b) for r, a, b in runs if b - a + 1 >= 0.8 * W and b - a + 1 <= 1.3 * W]
    centres = sorted(set(int(round((a + b) / 2)) for _, a, b in big))
    groups = []
    for c in centres:
        if groups and c - groups[-1][-1] <= 0.2 * W:
            groups[-1].append(c)
        else:
            groups.append([c])
    boxes = []
    for g in groups:
        cmid = float(np.median(g))
        rows = sorted(r for r, a, b in big if abs((a + b) / 2 - cmid) <= 0.2 * W)
        lines = [(a, b) for a, b in L._groups(rows, gap=1)]
        ci = int(round(cmid))
        i1, i2, i3 = int(0.2 * W), int(0.35 * W), int(0.45 * W)
        caps = []
        for r in range(r0, r1):
            row = m[r]
            if (row[ci - i2:ci - i1].any() and row[ci + i1:ci + i2].any()
                    and not row[ci - i3 - 8:ci - i3].any() and not row[ci + i3:ci + i3 + 8].any()):
                caps.append(r)
        boxes.append({"col": cmid, "lines": lines, "caps": [(a, b) for a, b in L._groups(caps, gap=1)]})
    return boxes, m, W


def read(image, at, color, stat, axis=None, by_position=False):
    """axis: (inner labels, top label, bottom label) as printed; default SI Fig. 8's.
    by_position: the level of a box is the fifth of the plot width it lies in (SI Figs. 9-10,
    where a line may have no box at some level); otherwise boxes are levels 1-5 in order."""
    y_axis, box = calibrate(image, *axis) if axis else calibrate(image)
    boxes, m, W = find_boxes(image, color, box)
    # a real box has at least two lines (its top and bottom edges)
    boxes = [b for b in boxes if len(b["lines"]) >= 2]
    if by_position:
        width = (box[2] - box[0]) / 5.0
        pos = {}
        for b in boxes:
            pos.setdefault(int((b["col"] - box[0]) // width), b)
        boxes = [pos.get(i) for i in range(5)]
    out = []
    mis = L.misfit(y_axis)
    for s in at:
        x = float(s)
        i = int(round(x)) - 1
        if i < 0 or i >= len(boxes) or boxes[i] is None:
            out.append({"x": x, "y": None, "note": "no box of this colour at this level"})
            continue
        bx = boxes[i]
        lines = bx["lines"]
        top, bot = lines[0], lines[-1]
        if stat == "q3":
            seg, note = top, "top edge of the box"
        elif stat == "q1":
            seg, note = bot, "bottom edge of the box"
        elif stat == "median":
            if len(lines) < 3:
                out.append({"x": x, "y": None, "note": "median line not separate from the box edges"})
                continue
            mid = ((top[0] + top[1]) / 2 + (bot[0] + bot[1]) / 2) / 2
            seg = min(lines[1:-1], key=lambda L_: abs((L_[0] + L_[1]) / 2 - mid))
            note = f"median line ({len(lines)} lines in the box)"
        else:
            if stat == "p95":
                cands = [c for c in bx["caps"] if c[1] < top[0] - 2]
                seg = max(cands, key=lambda c: c[1]) if cands else None
            else:
                cands = [c for c in bx["caps"] if c[0] > bot[1] + 2]
                seg = min(cands, key=lambda c: c[0]) if cands else None
            if seg is None:
                out.append({"x": x, "y": None, "note": "whisker cap not found (hidden by outlier dots or the frame)"})
                continue
            note = "whisker cap nearest the box"
        row = (seg[0] + seg[1]) / 2
        half = (seg[1] - seg[0] + 1) / 2 + 1.0
        out.append(L.reading(x, y_axis, row, half, bx["col"], note=note + f"; misfit {mis:.1f} px"))
    return out
