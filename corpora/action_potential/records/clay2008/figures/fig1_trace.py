"""Fig. 1 (page 2, 1200 dpi): the squid axon's membrane potential at times after its spike's peak.

Calibration, all from the image:
- voltage: the vertical scale bar (the thin ink component < 25 px wide and > 400 px tall) runs from
  0 mV (its top end, labelled '0 mV') to -50 mV (its bottom end, labelled '-50');
- time: the long horizontal bar under the trace (the thin component > 1500 px wide), labelled 80 ms,
  end to end;
- time zero: the peak of the spike, the column(s) of the trace's topmost ink.
The trace is the largest ink component. At each time, the centre of the trace's ink in the 5 columns
around it; the interval is half that run plus 2 px, plus 2 px for each end of the voltage bar.
"""
import numpy as np
from scipy import ndimage as ndi


def read(image, at):
    ink = image[..., :3].astype(int).max(axis=2) < 128
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    vbar = hbar = None
    sizes = ndi.sum(ink, lab, range(1, n + 1))
    tr = int(np.argmax(sizes)) + 1
    for i, sl in enumerate(objs, start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if i != tr and w < 25 and h > 400:
            vbar = sl
        if i != tr and h < 25 and w > 1500:
            hbar = sl
    top, bot = vbar[0].start, vbar[0].stop - 1
    mv_per_px = 50.0 / (bot - top)
    ms_per_px = 80.0 / (hbar[1].stop - hbar[1].start - 1)
    m = lab == tr
    rows = np.nonzero(m.any(axis=1))[0]
    r_top = rows[0]
    pk = float(np.mean(np.nonzero(m[r_top:r_top + 3].any(axis=0))[0]))
    desc = (f"0/-50 mV bar rows {top}-{bot}; 80 ms = cols {hbar[1].start}-{hbar[1].stop - 1}; "
            f"peak at col {pk:.0f}")
    res = []
    for t in at:
        c = int(round(pk + t / ms_per_px))
        sel = np.nonzero(m[:, c - 2:c + 3].any(axis=1))[0]
        if len(sel) == 0:
            res.append({"x": t, "y": None, "note": f"no trace at column {c}"})
            continue
        a, b = float(sel.min()), float(sel.max())
        row = (a + b) / 2.0
        half = (b - a + 1) / 2.0 + 2.0
        y = -(row - top) * mv_per_px
        e = (half + 2.0) * mv_per_px + abs(y) * 4.0 / (bot - top)
        res.append({"x": t, "y": y, "lo": y - e, "hi": y + e, "px": [float(c), row],
                    "px_lo": row - half, "px_hi": row + half, "note": desc})
    return res
