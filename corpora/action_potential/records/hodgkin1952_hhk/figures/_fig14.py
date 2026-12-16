"""Shared calibration and tracing for Fig. 14 (p. 17), rendered at 1200 dpi.

Five records of membrane current (inward up) for depolarizations of 91, 104, 117, 130 and 143 mV,
labelled at their right ends, top to bottom in that order.

- current: the scale bar 'I 1 mA/cm2' (the tall thin component at the upper right; its cap rows are
  where it is widest within 40 px of each end). Zero is the thick resting line at the far left
  (its centre row), the current before the step.
- time: the row of 4 kc/s marks under the records (small dashes within 400 px below the records, so
  that the '4 kcyc./sec.' label and the caption are not taken); their spacing is 0.25 ms (least
  squares on index, misfit reported). Time zero is the point where the five records leave the
  resting line (the leftmost column of the merged records): the step itself is not marked, so the
  origin is uncertain by the width of that junction, which is reported.

Each record is followed from its right end leftwards, column by column, taking in each column the
dark run nearest the record's row in the previous column. Where two records share a run (near the
junction) the interval is widened by half the excess thickness.
"""
import numpy as np
from scipy import ndimage as ndi


def _runs(v):
    idx = np.nonzero(v)[0]
    if idx.size == 0:
        return []
    out, s = [], idx[0]
    for p, q in zip(idx[:-1], idx[1:]):
        if q - p > 1:
            out.append((s, p))
            s = q
    out.append((s, idx[-1]))
    return out


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    lab, n = ndi.label(dark)
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(dark, lab, index=np.arange(1, n + 1))
    # scale bar: tall (> 200 px), narrow (< 150 px) component in the right half, upper third
    bar = None
    for i, sl in enumerate(objs):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 200 and w < 150 and sl[1].start > 0.5 * W and sl[0].stop < 0.4 * H:
            m = lab[sl] == i + 1
            wid = m.sum(axis=1)
            bar = (sl[0].start + int(np.argmax(wid[:40])), sl[0].start + h - 40 + int(np.argmax(wid[-40:])))
    if bar is None:
        raise ValueError("no scale bar")
    # the records: the largest component
    rec = int(np.argmax(sizes)) + 1
    sl = objs[rec - 1]
    mask = lab == rec
    # the resting line: the thick component at the far left, left of the records
    rest = None
    for i, s2 in enumerate(objs):
        if s2[1].start < 0.05 * W and (s2[1].stop - s2[1].start) > 200 and (s2[0].stop - s2[0].start) < 120:
            rr, cc = np.nonzero(lab[s2] == i + 1)
            rest = (float(rr.mean() + s2[0].start), s2[1].stop)
    if rest is None:
        raise ValueError("no resting line")
    junction = sl[1].start
    # time marks: small components below the records, in one row
    marks = []
    for i, s2 in enumerate(objs):
        h, w = s2[0].stop - s2[0].start, s2[1].stop - s2[1].start
        if sl[0].stop < s2[0].start < sl[0].stop + 400 and 200 < sizes[i] < 6000 and w < 160 and h < 100:
            rr, cc = np.nonzero(lab[s2] == i + 1)
            marks.append((float(cc.mean() + s2[1].start), float(rr.mean() + s2[0].start)))
    if len(marks) < 10:
        raise ValueError("expected a row of time marks, found %d" % len(marks))
    rmed = np.median([m[1] for m in marks])
    raw = sorted(m[0] for m in marks if abs(m[1] - rmed) < 60)
    merged = []                                     # a scanned dash can break into pieces
    for c in raw:
        if merged and c - merged[-1][-1] < 60:
            merged[-1].append(c)
        else:
            merged.append([c])
    cols = np.array([float(np.mean(g)) for g in merged])
    sp =float(np.median(np.diff(cols)))
    idx = np.round((cols - cols[0]) / sp)
    a, b = np.polyfit(idx * 0.25, cols, 1)
    tmis = float(np.max(np.abs(np.polyval([a, b], idx * 0.25) - cols)))
    return {"mask": mask, "bar": bar, "zero": rest[0], "junction": junction, "right": sl[1].stop,
            "t": (float(a), tmis)}


def tracks(cal):
    """Each record's centre row in every column from its right end to the junction."""
    mask = cal["mask"]
    c_end = cal["right"] - 40
    rs = _runs(mask[:, c_end])
    if len(rs) != 5:
        raise ValueError("expected 5 records at the right end, found %d" % len(rs))
    rows = [0.5 * (r[0] + r[1]) for r in rs]
    out = [dict() for _ in rows]
    for c in range(c_end, cal["junction"], -1):
        rs = _runs(mask[:, c])
        if not rs:
            break
        for k in range(5):
            r = min(rs, key=lambda z: abs(0.5 * (z[0] + z[1]) - rows[k]))
            rows[k] = 0.5 * (r[0] + r[1])
            out[k][c] = (rows[k], r[1] - r[0] + 1)
    return out


def read_record(image, at, k):
    cal = calibrate(image)
    tr = tracks(cal)[k]
    a, tmis = cal["t"]
    top, bot = cal["bar"]
    scale = 1.0 / (bot - top)                       # mA/cm2 per px
    widths = sorted(v[1] for v in tr.values())
    width = float(widths[len(widths) // 4])         # the line's own thickness
    out = []
    for t in at:
        t = float(t)
        c = int(round(cal["junction"] + a * t))
        if c not in tr or c - 15 not in tr or c + 15 not in tr:
            out.append({"x": t, "y": None, "note": "outside the traced record"})
            continue
        row, thick = tr[c]
        dr = (tr[c + 15][0] - tr[c - 15][0]) / 30.0
        expected = width * float(np.sqrt(1 + dr * dr))
        dpx = 3.0 + abs(dr) * (3.0 + tmis)
        note = ("record %d from the top; %d px run (line %.0f px); 1 mA/cm2 = %d px; zero = resting line "
                "(row %.0f); t from the junction (col %d), 0.25 ms per %.1f px mark spacing; interval: 3 px "
                "+ slope x (3 + %.1f px mark misfit)" % (k + 1, thick, width, bot - top, cal["zero"],
                                                        cal["junction"], a * 0.25, tmis))
        if thick > 1.4 * expected:
            dpx += 0.5 * (thick - expected)
            note += " + half the excess thickness (records merge here)"
        y = (cal["zero"] - row) * scale
        dy = dpx * scale + abs(y) * (3.0 * np.sqrt(2) / (bot - top))
        note += " + bar-cap scale error"
        out.append({"x": t, "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(row)], "px_lo": float(row + dy / scale), "px_hi": float(row - dy / scale),
                    "note": note})
    return out
