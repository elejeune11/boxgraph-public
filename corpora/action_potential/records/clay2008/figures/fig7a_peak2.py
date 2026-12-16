"""Fig. 7(a) (page 5, 1200 dpi): time of the HH model's second spike peak after the first peak.

The panel superimposes the first 25 ms of the two simulations of Fig. 6; the first spikes coincide, and
only the HH trace fires a second spike (labelled HH).
Calibration, all from the image:
- time: the 3 ms bar, the thin (< 25 px tall) horizontal ink component 300-700 px wide lowest in the crop,
  end to end;
- the traces: the ink components taller than 500 px (the two superimposed traces with their leader
  lines). Their upper envelope (topmost ink row per column) has the first peak at its global minimum row;
  the second peak is the minimum of the envelope after the envelope has come down below the bottom
  end of the 0/-50 mV bar (the thin vertical component), i.e. after the first spike has repolarized.
A peak's column is the mean column of envelope points within 3 px of its top row; the interval is half
that span plus 2 px for each peak, plus 2 px at each end of the time bar (relative).
"""
import numpy as np
from scipy import ndimage as ndi


def _peak(env, c0, c1):
    seg = env[c0:c1]
    top = np.nanmin(seg)
    cols = np.nonzero(seg <= top + 3)[0] + c0
    return float(cols.mean()), float((cols.max() - cols.min()) / 2.0), top


def read(image, at):
    ink = image[..., :3].astype(int).max(axis=2) < 128
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    bar, vbar, keep = None, None, np.zeros(n + 1, bool)
    for i, sl in enumerate(objs, start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h < 25 and 300 <= w <= 700 and (bar is None or sl[0].start > bar[0].start):
            bar = sl
        if w < 25 and h > 300:
            vbar = sl
        if h > 500:
            keep[i] = True
    tr = keep[lab]
    env = np.full(ink.shape[1], np.nan)
    for c in range(ink.shape[1]):
        r = np.nonzero(tr[:, c])[0]
        if len(r):
            env[c] = r[0]
    ms_per_px = 3.0 / (bar[1].stop - bar[1].start - 1)
    p1, h1, _ = _peak(env, 0, len(env))
    low = vbar[0].stop - 1
    after = np.nonzero((np.arange(len(env)) > p1) & (env > low))[0]
    c_down = int(after[0])
    p2, h2, _ = _peak(env, c_down, len(env))
    dt = (p2 - p1) * ms_per_px
    e = (h1 + h2 + 4.0) * ms_per_px + dt * 4.0 / (bar[1].stop - bar[1].start - 1)
    out = []
    for x in at:
        if int(round(x)) != 2:
            out.append({"x": x, "y": None, "note": "only the second spike is in this panel"})
            continue
        out.append({"x": x, "y": dt, "lo": dt - e, "hi": dt + e, "px": [p2, float(env[int(round(p2))])],
                    "note": f"peaks at cols {p1:.0f} and {p2:.0f}; 3 ms = cols {bar[1].start}-{bar[1].stop - 1}"})
    return out
