"""The measured current records of Figs. 1, 2, 3B and 6A, each read against its own pair of scale bars.

- Scale: the L of the two bars is one connected piece of ink; each bar is measured from its free end to the
  centre line of the other bar. Half a stroke is kept as the uncertainty of its length.
- Zero current: the mean level of the trace before the step, or, where no such level is drawn (Fig. 2 ionic tail,
  Fig. 6A), the common final level.
- Zero time: where the trace leaves that level, or its first point.
- A value: the median centre of the ink within a few columns of the wanted time.
Pixel positions (rough windows, in the units of a reduced view, times the factor k) are the only numbers typed in
besides the labels of the scale bars.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

_s = importlib.util.spec_from_file_location("_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

GATING_TIMES = [0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 2.8]      # ms, Fig. 1; the spike's top is added
K1, K2, K3, K6 =5600 / 2576, 5300 / 2576, 3400 / 2029, 2500 / 2117
BAR1 = dict(k=K1, bar=(2103, 250), label=(20.0, 1.0))
BAR1I = dict(k=K1, bar=(2101, 1120), label=(500.0, 5.0))
BAR2G = dict(k=K2, bar=(1183, 1100), label=(35.0, 4.0))
BAR3 = dict(k=K3, bar=(932, 600), label=(25.0, 2.0))
BAR6 = dict(k=K6, bar=(1343, 800), label=(400.0, 2.0), mask=[((1170, 1960), (440, 1300))])      # 0.4 mA/cm2 in uA/cm2

# box: x0, x1, y0, y1 of the trace; base: columns before the step; leave: (columns, rows) searched for the first
# ink that has left the level; w: half width of the reading window, ms
SPEC = {
    "fig1_Ig_MS": dict(BAR1, box=(120, 800, 50, 700), base=(135, 250), leave=((255, 275), (560, 620)), w=0.02, peak=True),
    "fig1_Ig_NO3": dict(BAR1, box=(945, 1595, 280, 700), base=(985, 1070), leave=((1074, 1095), (560, 620)), w=0.02, peak=True),
    "fig1_I_MS": dict(BAR1I, box=(55, 690, 860, 1390), base=(66, 92), leave=((92, 110), (1217, 1224)), w=0.02),
    "fig1_I_NO3": dict(BAR1I, box=(975, 1645, 870, 1390), base=(988, 1013), leave=((1013, 1032), (1217, 1226)), w=0.02),
    "fig2_on_K": dict(k=K2, bar=(498, 600), label=(500.0, 4.0), box=(130, 1112, 60, 520), base=(142, 180),
                      leave=((178, 195), (465, 490)), w=0.03, mask=[((275, 310), (150, 285)), ((400, 800), (420, 800))]),
    "fig2_on_g": dict(BAR2G, box=(105, 1100, 815, 1255), base=(112, 180), leave=((180, 200), (1120, 1180)), w=0.06,
                      mask=[((240, 280), (980, 1095))]),
    "fig2_off_K": dict(k=K2, bar=(1902, 580), label=(150.0, 4.0), box=(1575, 2425, 120, 545), final=(2300, 2415), w=0.04,
                       mask=[((1800, 2200), (420, 800))]),
    "fig2_off_g": dict(BAR2G, box=(1515, 2430, 825, 1240), base=(1522, 1560), leave=((1562, 1580), (900, 960)), w=0.06),
    "fig3b_on": dict(BAR3, box=(100, 1450, 850, 1465), base=(125, 230), leave=((255, 300), (850, 1000)), w=0.03,
                     mask=[((780, 1330), (360, 940))]),
    "fig3b_off": dict(BAR3, box=(1435, 1870, 1445, 1740), base=(125, 230), basebox=(1370, 1465),
                      leave=((1435, 1470), (1460, 1490)), w=0.03),
    "fig6a_D03": dict(BAR6, box=(325, 1890, 110, 1425), final=(1700, 1880), pick=0, w=0.004),
    "fig6a_D1": dict(BAR6, box=(325, 1890, 110, 1425), final=(1700, 1880), pick=1, w=0.004),
    "fig6a_D10": dict(BAR6, box=(325, 1890, 110, 1425), final=(1700, 1880), pick=2, w=0.004),
}


def scale(d, s):
    """px per uA/cm2, px per ms and the half stroke, from the connected L of the scale bars"""
    k, (cx, cy) = s["k"], s["bar"]
    lab, _ = ndimage.label(d, structure=np.ones((3, 3)))
    row = lab[int(cy * k), int((cx - 12) * k):int((cx + 12) * k)]
    n = int(row[row > 0][0])
    r, c = np.nonzero(lab == n)
    th = float(np.median((lab == n)[int((cy - 40) * k):int((cy + 40) * k)].sum(axis=1)))
    H, W = r.max() - r.min() + 1 - th / 2, c.max() - c.min() + 1 - th / 2
    return H / s["label"][0], W / s["label"][1], th / 2 / H, th / 2 / W


def read(image, at, name):
    s, d = SPEC[name], C.dark_mask(image)
    k = s["k"]
    per_uA, per_ms, eH, eW = scale(d, s)
    d = d.copy()
    for (a, b), (p, q) in s.get("mask", []):       # arrows, scale bars and their lettering
        d[int(p * k):int(q * k), int(a * k):int(b * k)] = False
    x0, x1, y0, y1 = (int(v * k) for v in s["box"])

    def rows(c, lo=y0, hi=y1):
        return [(a + lo, b + lo) for a, b in C.runs(d[lo:hi, c], min_len=4)]

    def centre(cols, lo=y0, hi=y1):
        v = [np.mean([rs[0][0], rs[-1][1]]) for rs in (rows(c, lo, hi) for c in cols) if rs]
        return float(np.mean(v)), float(np.std(v))

    if "base" in s:
        lo, hi = (int(v * k) for v in s.get("basebox", s["box"][2:]))
        zero, sd = centre(range(int(s["base"][0] * k), int(s["base"][1] * k)), lo, hi)
        (a, b), (p, q) = s["leave"]
        sub = d[int(p * k):int(q * k), int(a * k):int(b * k)]
        firsts = [np.flatnonzero(v) for v in sub if v.any()]
        c0 = int(a * k) + float(min(f[0] for f in firsts)) + 5
        what = "zero: the level before the step; time from where the trace leaves it"
    else:
        zero, sd = centre(range(int(s["final"][0] * k), int(s["final"][1] * k)))
        c0 = next(c for c in range(x0, x1) if rows(c)) + (5 if name == "fig2_off_K" else 12)
        what = "zero: the final level; time from the first point of the trace"
    g = lambda r: (zero - r) / per_uA  # noqa: E731
    out = []

    def add(t, c, r, e, note):
        y = g(r)
        ey = e / per_uA + abs(y) * eH
        out.append({"x": float(t), "y": float(y), "lo": float(y - ey), "hi": float(y + ey), "px": [float(c), float(r)],
                    "px_lo": float(r + ey * per_uA), "px_hi": float(r - ey * per_uA), "note": note + "; " + what})

    if s.get("peak"):
        r, c = np.nonzero(d[y0:y1, x0:x1])
        top = r.min() + y0
        cc = float(c[r < r.min() + 12].mean()) + x0
        add((cc - c0) / per_ms, cc, top + 6, 8 + sd, "the top of the spike, at the centre of the stroke")
    for t in at:
        c = c0 + t * per_ms
        w = max(2, s["w"] * per_ms)
        cen, half, why = [], [], ""
        for q in range(int(round(c - w)), int(round(c + w)) + 1):
            rs = rows(q)
            if "pick" in s:
                rs = [u for u in rs if u[1] - u[0] > 6]
                if len(rs) < 3 and s["pick"] == 1:
                    continue
                if not rs:
                    continue
                u = rs[s["pick"]] if len(rs) >= 3 else rs[0 if s["pick"] == 0 else -1]
            elif rs:
                u = (rs[0][0], rs[-1][1])
            else:
                continue
            cen.append((u[0] + u[1]) / 2)
            half.append((u[1] - u[0]) / 2)
        if not cen:
            out.append({"x": t, "y": None, "note": "the curve cannot be told from its neighbours here"})
            continue
        r = float(np.median(cen))
        slope = abs(np.polyfit(range(len(cen)), cen, 1)[0]) if len(cen) > 2 else 0.0
        resid = float(np.std(np.array(cen) - np.polyval(np.polyfit(range(len(cen)), cen, 1), range(len(cen))))) if len(cen) > 2 else 0.0
        # half the half-stroke, 3 px, the scatter within the window, the scatter of the zero, 4 px and the bar on the time axis
        e = min(float(np.median(half)), 40) * 0.5 + 3 + 2 * resid + sd / 2 + slope * (4 + eW * t * per_ms)
        add(t, c, r, e, "centre of the stroke" + why)
    return sorted(out, key=lambda p: p["x"])
