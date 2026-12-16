"""Fig. 2 (p. 3), rendered at 1800 dpi: membrane current records A-G of axon 41 at 3.5 degC,
depolarization of 97.5 mV lasting 0.05, 0.08, 0.19, 0.32, 0.91, 1.6 and 2.6 msec.

There are no axes; the legend says the time and current calibration apply to all records.
Everything is calibrated from marks found in the image:
  time: the row of dots at the bottom (the dark blobs in the lowest tenth of the crop) and the
        digits printed under some of them (the dark blobs below the dots), labelled 0, 1, 2, 3, 4
        msec from the left. Each label is matched to the dot above it, and a straight line is
        fitted through the five labelled dots (misfit = largest residual). The dots are spaced
        by hand and irregularly, so the misfit is several px.
  current: the vertical scale bar labelled 2 mA/cm2 (the longest unbroken vertical run right
        of the middle of the crop, between records D and E); its length is the distance
        between the centres of its end caps. Zero for a record is the short flat stroke drawn
        before t = 0 (traced from its own seed; its median row). Inward current is drawn
        upward (Fig. 1 legend: 'in this and all other figures except Fig. 13') and is read
        as positive.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

BAR_VALUE = 2.0  # mA/cm2, label on the page


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def time_axis(fr):
    d = fr.dark
    Hh, W = d.shape
    lo = int(0.9 * Hh)
    lab, n = ndi.label(d[lo:])
    objs = ndi.find_objects(lab)
    blobs = []
    for i, sl in enumerate(objs, 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        rr, cc = np.nonzero(lab[sl] == i)
        if len(rr) < 300:
            continue
        blobs.append((float(cc.mean() + sl[1].start), float(rr.mean() + sl[0].start + lo), h, w))
    # dots: wider than tall; digits: taller than wide, lying below the dots
    dots = [b for b in blobs if b[3] > b[2]]
    dot_row = float(np.median([b[1] for b in dots]))
    dots = sorted(b for b in dots if abs(b[1] - dot_row) < 60)
    digits = sorted(b for b in blobs if b[2] >= b[3] and b[1] > dot_row + 60 and b[2] > 80)
    # the digits '0'..'4' (the 'msec.' letters stand right of the '4' at the same height and are
    # smaller); take the five tallest glyphs' columns, left to right
    digits = sorted(sorted(digits, key=lambda b: -b[2])[:5])
    if len(digits) != 5:
        raise ValueError("found %d digit labels" % len(digits))
    px = []
    for g in digits:
        dc = min(dots, key=lambda b: abs(b[0] - g[0]))
        if abs(dc[0] - g[0]) > 80:
            raise ValueError("label at %.0f has no dot above it" % g[0])
        px.append(dc[0])
    ax, bx, misx = C.fit(np.array(px), np.arange(5) * 1.0)
    return ax, bx, misx, px, dot_row


def setup(image, zero_seed):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    ax, bx, misx, px, dot_row = time_axis(fr)
    # scale bar: the longest vertical run right of the middle, above the dot row
    best = None
    for c in range(W // 2, W):
        rr = _runs(d[:int(dot_row) - 200, c])
        if rr:
            s, e = max(rr, key=lambda q: q[1] - q[0])
            if best is None or e - s > best[0]:
                best = (e - s, c, s, e)
    _, bcol, s, e = best
    width = np.median([_longest(d[r, bcol - 60:bcol + 60]) for r in range((s + e) // 2 - 20, (s + e) // 2 + 20)])
    caps = [r for r in range(s - 5, e + 5) if _longest(d[r, bcol - 80:bcol + 80]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.25 * (len(top) + len(bot))
    c0 = (0.0 - bx) / ax
    zp = C.trace(d, zero_seed, max_gap=4)
    zrows = np.array([zp[k][0] for k in sorted(zp) if k < c0 - 20])
    n = len(zrows)
    zrows = zrows[n // 10: n - n // 10] if n > 10 else zrows
    z = float(np.median(zrows))
    z_sd = float(np.std(zrows))
    ay = -BAR_VALUE / (r_bot - r_top)
    by = -ay * z
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": cap_sd + 2 * z_sd + 1.0,
           "xticks": list(zip(px, range(5))), "bar": (bcol, r_top, r_bot), "zero_row": z}
    return fr, cal


def read(image, at, zero_seed, seed, note, max_gap=10):
    fr, cal = setup(image, zero_seed)
    out = H.trace_reading(cal, fr, seed, at, "%s; scale bar %.0f px, zero row %.1f, time misfit %.1f px"
                          % (note, cal["bar"][2] - cal["bar"][1], cal["zero_row"], cal["misx"]), max_gap=max_gap)
    return H.finish(fr, out)


def read_tops(image, records):
    """The top of each tail: records is a list of (label, zero_seed, top_seed). The tail's
    ink is the connected dark component nearest the seed (within 150 px); its top is its
    highest row, taken half a line width lower (the centre of the pen stroke), at the mean
    column of its highest rows. The interval covers half a line width each way."""
    out = []
    for label, zero_seed, top_seed in records:
        fr, cal = setup(image, zero_seed)
        d = fr.dark
        c0, r0 = int(top_seed[0]), int(top_seed[1])
        win = 150
        sub = d[r0 - win:r0 + win + 1, c0 - win:c0 + win + 1]
        lab, n = ndi.label(sub)
        rr, cc = np.nonzero(sub)
        k = int(np.argmin((rr - win) ** 2 + (cc - win) ** 2))
        comp = lab == lab[rr[k], cc[k]]
        # follow the component beyond the window: label the whole image and take the same one
        full, _ = ndi.label(d)
        comp_id = full[rr[k] + r0 - win, cc[k] + c0 - win]
        prr, pcc = np.nonzero(full[max(0, r0 - 600):r0 + 600, max(0, c0 - 600):c0 + 600] == comp_id)
        prr = prr + max(0, r0 - 600)
        pcc = pcc + max(0, c0 - 600)
        rmin = prr.min()
        topc = pcc[prr <= rmin + 3]
        # line width: the horizontal run of the stroke 60 px below the top
        w = _longest(d[rmin + 60, int(topc.mean()) - 60:int(topc.mean()) + 60])
        c = float(topc.mean())
        r = float(rmin) + 0.5 * w
        del comp
        p = H.point(cal, c, r, 0.5 * w + 2.0, "record %s: top of the tail, line %d px" % (label, w))
        out += H.finish(fr, [p])
    return out
