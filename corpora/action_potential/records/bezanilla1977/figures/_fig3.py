"""Fig. 3 (p. 7): two-pulse records, photographed families of sweeps.

test: the peak of each test-pulse current. The lowest point of its stroke less half a stroke (10 px), measured from the
middle of the zero band at the same column. The band is many superposed zero lines, thicker to the right: its half
height less half a line (14 px) goes into the interval. Peaks hidden in the tangle are left out.
cond: the heavy dots (I_Na at the end of each conditioning pulse), where a dot can be told from its neighbours.
Current: the 0.4 mA/cm2 bar of the bottom frame, for all frames.
Duration: not printed beyond 1.2 ms. The first seven test peaks of each frame are the durations labelled in the top frame
(0 to 1.2 ms); lines of one common slope through them give the px per ms with which every other peak is placed. A dot's
time runs from the start of the sweep with no conditioning pulse, on the same scale.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("bezanilla_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

LABELS = [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2]
BAND = {"m20": ((227, 243), (3013, 266)), "m30": ((148, 2378), (2948, 2341)), "m35": ((160, 4515), (2920, 4497))}
TEST = {"m20": [(311, 1544), (370, 1550), (429, 1515), (490, 1480), (552, 1435), (615, 1365), (675, 1307), (738, 1232),
                (932, 1048), (1187, 838), (1312, 757), (2541, 433), (2880, 421)],
        "m30": [(250, 3713), (310, 3700), (370, 3677), (433, 3642), (497, 3600), (560, 3550), (622, 3490), (685, 3425),
                (748, 3365), (813, 3305), (878, 3253), (1005, 3150), (1128, 3062), (1258, 2988), (1515, 2855), (1840, 2743), (2809, 2589)],
        "m35": [(233, 5793), (292, 5790), (352, 5773), (413, 5750), (475, 5713), (538, 5678), (602, 5630), (668, 5582),
                (730, 5545), (792, 5490), (857, 5452), (980, 5370), (1110, 5297), (1232, 5242), (1488, 5126), (1805, 5019),
                (2123, 4939), (2446, 4883), (2775, 4837)]}
DOTS = {"m20": [(405, 295), (470, 517), (535, 702), (900, 1095), (1028, 995), (1168, 905), (1295, 815), (1548, 663), (1872, 528), (2458, 450)],
        "m30": [(380, 2450), (445, 2512), (500, 2565), (560, 2602), (630, 2652), (1225, 2645), (1483, 2600), (1796, 2532), (2119, 2494), (2446, 2453)],
        "m35": [(1465, 4619), (1771, 4606), (2098, 4594), (2414, 4572), (2737, 4565)]}


def per_mA(d):
    w = d[5200:5850, 1995:2050]
    rows = np.nonzero(w.any(axis=1))[0] + 5200
    top = L.runs(d[5200:5320, 2060])[0]
    return (rows[-1] - (top[0] + top[1]) / 2.0 - 5200) / 0.4


def tip(d, seed):
    """Lowest point of the stroke at a seed on its rounded end: the lowest end, no more than 14 px below the seed, of the
    dark runs that pass 12 px above it. The bound keeps out an arrow head or a dot that touches the end."""
    best = None
    for c in range(seed[0] - 14, seed[0] + 15):
        for a, b in L.runs(d[seed[1] - 60:seed[1] + 15, c]):
            if a <= 48 <= b and (best is None or b + seed[1] - 60 > best):
                best = b + seed[1] - 60
    row = best - 10
    q = min(L.runs(d[row, seed[0] - 45:seed[0] + 46]), key=lambda t: abs((t[0] + t[1]) / 2.0 - 45))
    return seed[0] - 45 + (q[0] + q[1]) / 2.0, float(best)


def band(d, key, c):
    (c0, r0), (c1, r1) = BAND[key]
    lim = []
    for k in range(max(c0 + 10, int(c) - 90), min(c1 - 10, int(c) + 90), 2):
        r = int(r0 + (r1 - r0) * (k - c0) / float(c1 - c0))
        for a, b in L.runs(d[r - 90:r + 90, k]):
            if a <= 90 <= b:
                lim.append((a + r - 90, b + r - 90))
    a, b = np.median(lim, axis=0)
    return (a + b) / 2.0, (b - a) / 2.0


def read(rid, image, at):
    d = L.dark(image)
    _, kind, key = rid.split("_")
    scale = per_mA(d)
    tips = [tip(d, s) for s in TEST[key]]
    # one time scale for the three frames (each with its own origin): least squares over their 21 labelled peaks
    x = np.concatenate([[t[0] for t in (tip(d, s) for s in TEST[k][:7])] for k in ("m20", "m30", "m35")]).reshape(3, 7)
    u, v = x - x.mean(axis=1, keepdims=True), np.array(LABELS) - np.mean(LABELS)
    a = float((u * v).sum() / (u * u).sum())
    b = float(np.mean(LABELS) - a * np.mean([t[0] for t in tips[:7]]))
    mis = float(np.max(np.abs(u - v / a)))
    out = []
    if kind == "test":
        for c, r in tips:
            z, half = band(d, key, c)
            r0 = r - 10
            err = float(np.hypot(6, max(6.0, half - 14)))
            out.append(L.point({"fx": lambda q: a * q + b, "fy": lambda q: -(q - z) / scale}, c, r0, err,
                               "peak of the test current; +-%.0f px, mostly the zero band; time from the spacing of the labelled peaks (misfit %.1f px)" % (err, mis)))
        return out
    z, _ = band(d, key, tips[0][0])
    row = int(z + (tips[0][1] - z) * 0.45)
    start = np.median([q[0] + BAND[key][0][0] for q in (L.runs(d[r, BAND[key][0][0]:BAND[key][0][0] + 400])[0] for r in range(row, row + 60)
                                                       if d[r, BAND[key][0][0]:BAND[key][0][0] + 100].any())]) + 5
    for s in DOTS[key]:
        c, r, rad, score = L.marker(d, s, "filled", 36, reach=14)
        z, half = band(d, key, c)
        err = float(np.hypot(8, max(6.0, half - 14)))
        out.append(L.point({"fx": lambda q: a * (q - start), "fy": lambda q: -(q - z) / scale}, c, r, err,
                           "heavy dot; +-%.0f px, mostly the zero band; time +-0.05 ms; match %.2f" % (err, score)))
    return out
