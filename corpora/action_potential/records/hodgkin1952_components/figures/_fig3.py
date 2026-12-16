"""Fig. 3 (p. 4), rendered at 1800 dpi: membrane current of axon 25 at 5 degC for a 110 mV
depolarization lasting 0.28 msec, in sea water (A) and in choline sea water (B).

There are no axes. Everything is calibrated from marks found in the image:
  time: the time bar at the bottom (the row with the longest unbroken run in the lowest sixth)
        and the nine ticks standing up from it; the labels 0, 0.2, 0.4, 0.6, 0.8 msec stand
        under every other tick from the left, so the ticks are 0.1 msec apart;
  current: records A and B each have a vertical scale bar at the upper right labelled
        2 mA/cm2 (the longest unbroken vertical run in the record's band of rows, right half of
        the crop); its length is the distance between the centres of its end caps. Zero for a
        record is the short flat stroke drawn before t = 0 (traced from its own seed; its median
        row). Inward current is drawn upward (Fig. 1 legend) and read as positive.
Record C has no scale bar of its own and is not read.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

BANDS = {"A": ((0, 2000), 2.0), "B": ((2000, 3600), 2.0)}


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def setup(image, rec, zero_seed):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    lo = int(5 * Hh / 6)
    rl = np.array([_longest(d[r]) for r in range(lo, Hh)])
    tb = int(np.argmax(rl)) + lo
    band = [r for r in range(tb - 20, tb + 21) if r < Hh and _longest(d[r]) > 0.5 * rl.max()]
    r0 = min(band)
    a, b = max(_runs(d[tb]), key=lambda q: q[1] - q[0])
    xt = [c for c in range(a, b) if d[r0 - 25:r0, c].all()]
    xg = sorted(float(np.mean(g)) for g in C.group(xt) if len(g) <= 60)
    if len(xg) != 9:
        raise ValueError("%d time ticks: %s" % (len(xg), xg))
    ax, bx, misx = C.fit(np.array(xg), np.arange(9) * 0.1)
    (b0, b1), bar_value = BANDS[rec]
    best = None
    for c in range(W // 2, W):
        rr = _runs(d[b0:b1, c])
        if rr:
            s, e = max(rr, key=lambda q: q[1] - q[0])
            if best is None or e - s > best[0]:
                best = (e - s, c, s + b0, e + b0)
    _, bcol, s, e = best
    width = np.median([_longest(d[r, bcol - 60:bcol + 60]) for r in range((s + e) // 2 - 20, (s + e) // 2 + 20)])
    caps = [r for r in range(s - 5, e + 5) if _longest(d[r, bcol - 80:bcol + 80]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.25 * (len(top) + len(bot))
    zp = C.trace(d, zero_seed, max_gap=4)
    zrows = np.array([zp[k][0] for k in sorted(zp) if k < xg[0] - 20])
    n = len(zrows)
    zrows = zrows[n // 10: n - n // 10] if n > 10 else zrows
    z = float(np.median(zrows))
    z_sd = float(np.std(zrows))
    ay = -bar_value / (r_bot - r_top)
    by = -ay * z
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": cap_sd + 2 * z_sd + 1.0,
           "xticks": list(zip(xg, [0.1 * k for k in range(9)])), "bar": (bcol, r_top, r_bot), "zero_row": z}
    return fr, cal


def read(image, at, rec, zero_seed, seed, note, max_gap=10):
    fr, cal = setup(image, rec, zero_seed)
    out = H.trace_reading(cal, fr, seed, at, "%s; scale bar %.0f px, zero row %.1f, time ticks misfit %.1f px"
                          % (note, cal["bar"][2] - cal["bar"][1], cal["zero_row"], cal["misx"]), max_gap=max_gap)
    return H.finish(fr, out)
