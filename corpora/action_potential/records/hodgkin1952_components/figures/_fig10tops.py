"""Fig. 10 A and C (p. 13), rendered at 1800 dpi with the time bars of B and D below them:
the tops of the tails of inward current after each pulse (axon 17, 6 degC).

Everything is calibrated from marks found in the image:
  time: the time bar under the panel's half of the crop (the row with the longest unbroken
        run in the lowest fifth of that half) and the ticks standing up from it, labelled 0, 1,
        2, 3 msec from the left. The legend of Fig. 10 puts A over B and C over D on the same
        time scale.
  current: the panel's vertical scale bar labelled 1 mA/cm2 (the longest unbroken vertical run
        in that half above the time bar); its length is the distance between the centres of its
        end caps. Zero is the short flat stroke drawn before the trace starts (traced from its
        own seed; its median row). Inward current is drawn upward and read as positive.
A tail's top is a free end of a stroke standing above the envelope curve. From a seed near
it, the dark pixels connected to the seed within a 240 px window (80 px where the envelope
passes within reach of the top) are taken; the top is their
highest row, lowered by half the stroke's width (the centre of the pen), at the mean column
of the highest rows. The interval covers half the stroke width plus 2 px.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def setup(image, panel, zero_seed):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    c_lo, c_hi = (0, W // 2) if panel == "A" else (W // 2, W)
    sub = d[:, c_lo:c_hi]
    lo = int(Hh * 4 / 5)
    rl = np.array([_longest(sub[r]) for r in range(lo, Hh)])
    tb = int(np.argmax(rl)) + lo
    band = [r for r in range(tb - 20, tb + 21) if r < Hh and _longest(sub[r]) > 0.5 * rl.max()]
    r0 = min(band)
    a, b = max(_runs(sub[tb]), key=lambda q: q[1] - q[0])
    xt = [c for c in range(a, b) if sub[r0 - 25:r0, c].all()]
    xg = sorted(float(np.mean(g)) + c_lo for g in C.group(xt) if len(g) <= 40)
    if len(xg) != 4:
        raise ValueError("panel %s: %d time ticks %s" % (panel, len(xg), xg))
    ax, bx, misx = C.fit(np.array(xg), np.arange(4) * 1.0)
    top_rows = int(Hh * 0.45)  # the current panels lie in the upper part, above B and D
    cl = np.array([_longest(sub[:top_rows, c]) for c in range(sub.shape[1])])
    bc = int(np.argmax(cl))
    s, e = max(_runs(sub[:top_rows, bc]), key=lambda q: q[1] - q[0])
    width = np.median([_longest(sub[r, max(0, bc - 60):bc + 60]) for r in range((s + e) // 2 - 20, (s + e) // 2 + 20)])
    caps = [r for r in range(s - 5, e + 5) if _longest(sub[r, max(0, bc - 80):bc + 80]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.25 * (len(top) + len(bot))
    zp = C.trace(d, zero_seed, max_gap=4)
    zc = sorted(zp)
    zrows = np.array([zp[k][0] for k in zc])
    n = len(zrows)
    zrows = zrows[n // 10: n - n // 10] if n > 10 else zrows
    z = float(np.median(zrows))
    z_sd = float(np.std(zrows))
    ay = -1.0 / (r_bot - r_top)
    by = -ay * z
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": cap_sd + 2 * z_sd + 1.0,
           "xticks": list(zip(xg, [0.0, 1.0, 2.0, 3.0])), "bar": (bc + c_lo, r_top, r_bot), "zero_row": z}
    return fr, cal


def read_tops(image, panel, zero_seed, seeds):
    fr, cal = setup(image, panel, zero_seed)
    d = fr.dark
    out = []
    for seed in seeds:
        c0, r0 = int(seed[0]), int(seed[1])
        win = int(seed[2]) if len(seed) > 2 else 120  # smaller where the envelope passes close by
        sub = d[r0 - win:r0 + win + 1, c0 - win:c0 + win + 1]
        lab, n = ndi.label(sub)
        rr, cc = np.nonzero(sub)
        k = int(np.argmin((rr - win) ** 2 + (cc - win) ** 2))
        comp = lab == lab[rr[k], cc[k]]
        prr, pcc = np.nonzero(comp)
        rmin = prr.min()
        topc = pcc[prr <= rmin + 3]
        cmean = float(topc.mean()) + c0 - win
        rtop = float(rmin) + r0 - win
        w = _longest(d[int(rtop) + 40, int(cmean) - 50:int(cmean) + 50])
        r = rtop + 0.5 * w
        out.append(H.point(cal, cmean, r, 0.5 * w + 2.0, "panel %s: top of a tail, stroke %d px; scale bar %.0f px"
                           % (panel, w, cal["bar"][2] - cal["bar"][1])))
    return H.finish(fr, out)
