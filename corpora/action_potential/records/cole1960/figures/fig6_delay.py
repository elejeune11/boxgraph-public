"""Fig. 6 (p. 8): the two superposed records at +5 mv after 10 msec at -75 and at -175 mv, each as a
fraction of its own last level above the zero line.

Calibration, all from the image:
  - time from the eight marks (0.5, 1.0, ... 4.0 msec; the figure labels every second one), one
    straight line through their centres;
  - the tilt of the panel from a straight line through the same eight centres; heights are taken
    perpendicular to it and times along it;
  - zero current from the level stroke left of the records, which ends where the time axis is zero;
    it is carried under the records with the tilt.
There is no current scale: each record's height above that zero is divided by its own height at its
right-hand end (the mean over the last 0.1 msec), whatever that height is in ma/cm^2.

The two records are one connected stroke (they share the falling limb and the trough). After the
trough each column holds one run of ink where they are joined and two where they are apart: the
upper is the record that rises first, the lower the later one. The figure labels neither; the text
(p. 9) gives the delay to the "increased initial hyperpolarization", so the later is -175 mv.

Each record is returned as points (time, fraction) where it crosses LEVELS.
"""
import numpy as np
from scipy import ndimage as ndi

MARKS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]     # msec
LEVELS = [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
NAMES = ["-75 mv", "-175 mv"]                        # the earlier (upper) record first
END = 0.1                                            # msec at the right-hand end giving the last level


def _runs(v):
    e = np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0]))
    return [(int(a), int(b) - 1) for a, b in zip(e[::2], e[1::2])]


def calibrate(image):
    g = np.asarray(image, dtype=float)[..., :3].mean(axis=2)
    lab, _ = ndi.label(g < 0.5 * (np.percentile(g, 0.5) + np.percentile(g, 50)))
    objs = ndi.find_objects(lab)
    size = np.bincount(lab.ravel())
    size[0] = 0
    curve = int(np.argmax(size))

    def centre(i):
        rr, cc = np.nonzero(lab[objs[i - 1]] == i)
        return cc.mean() + objs[i - 1][1].start, rr.mean() + objs[i - 1][0].start

    # the zero stroke: the long flat stroke left of the records
    left = objs[curve - 1][1].start
    flat = [i for i, s in enumerate(objs, 1) if s[1].stop <= left and s[1].stop - s[1].start > 200
            and s[0].stop - s[0].start < 30]
    if len(flat) != 1:
        raise ValueError(f"expected one zero stroke, found {len(flat)}")
    zc, zr = centre(flat[0])
    # the time marks: small upright strokes just below the level of the zero stroke
    marks = sorted(centre(i) for i, s in enumerate(objs, 1)
                   if i != curve and 10 <= s[1].stop - s[1].start <= 35 and 50 <= s[0].stop - s[0].start <= 90
                   and zr - 5 <= s[0].start <= zr + 30)
    if len(marks) != len(MARKS):
        raise ValueError(f"expected {len(MARKS)} time marks, found {len(marks)}")
    mc, mr = np.array(marks).T
    s, _ = np.polyfit(mc, mr, 1)                     # rows per column
    row0 = float(mr.mean())
    bt, at = np.polyfit(mc + s * (mr - row0), MARKS, 1)
    mis = float(np.max(np.abs(at + bt * (mc + s * (mr - row0)) - MARKS)))
    return dict(ink=lab == curve, s=float(s), row0=row0, at=float(at), bt=float(bt), mis=mis, zc=zc, zr=zr,
                stroke_end=float(objs[flat[0] - 1][1].stop))


def trace(cal):
    """Per record, arrays (column, centre row, half height) after the trough, where the two are apart."""
    ink = cal["ink"]
    cols = np.flatnonzero(ink.any(axis=0))
    bottom = {c: _runs(ink[:, c])[-1][1] for c in cols}
    trough = max(bottom, key=bottom.get)
    out = [[], []]
    for c in cols[cols > trough]:
        rr = [ab for ab in _runs(ink[:, c]) if ab[1] - ab[0] >= 5]
        if len(rr) == 2:
            for k, (a, b) in enumerate(rr):
                out[k].append((c, 0.5 * (a + b), 0.5 * (b - a + 1)))
    return [np.array(o, float) for o in out]


def read(image, at):
    cal = calibrate(image)
    s, px_ms = cal["s"], abs(cal["bt"])
    out = []
    for name, p in zip(NAMES, trace(cal)):
        c, r, half = p.T
        t = cal["at"] + cal["bt"] * (c + s * (r - cal["row0"]))
        tilt = s * (c - cal["zc"])                   # how far the zero has moved down under the record
        h = cal["zr"] + tilt - r                     # px above zero
        # leave out the rounded pen end, then take the last END msec
        last = (t <= t.max() - 0.03) & (t > t.max() - 0.03 - END)
        top = float(h[last].mean())
        y = h / top
        for lev in LEVELS:
            up = np.flatnonzero((y[:-1] < lev) & (y[1:] >= lev))
            if len(up) == 0:
                out.append({"x": float(t[0]), "y": None, "note": f"record {name}: not found apart at {lev}"})
                continue
            j = int(up[0])
            w = slice(max(0, j - 15), j + 16)
            slope = abs(float(np.polyfit(t[w], y[w], 1)[0]))         # per msec
            x = float(np.interp(lev, y[j:j + 2], t[j:j + 2]))
            hw = float(np.median(half[w]))
            err = (slope * (cal["mis"] + px_ms)                       # marks' misfit and 1 px, in time
                   + hw / top                                         # half the stroke's height
                   + 0.5 * abs(tilt[j]) / top                         # half the tilt correction
                   + (2.0 * abs(1 - lev) + 3.0 * abs(lev)) / top)     # zero to 2 px, last level to 3 px
            out.append({"x": x, "y": float(lev), "lo": float(lev - err), "hi": float(lev + err),
                        "px": [float(c[j]), float(r[j])],
                        "note": f"record after {name}: centre of the line where it crosses this fraction of its own "
                                f"last level; slope {slope:.2f} per msec"})
    return out
