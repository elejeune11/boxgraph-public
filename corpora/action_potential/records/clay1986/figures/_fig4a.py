"""Fig. 4 A (p. 3): semilogarithmic tail currents of experiment C81.18 in 100 (b) and 300 mM K+ (a). Scales are the
2 ms bar and the vertical bar of one-half natural log unit. No zero of time or of the ordinate is printed: time
runs from the left end of each pair of records, and every record is read relative to its own height at the
first position asked for.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_clay", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_clay.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

COURSES = {
    "m60a": [(175, 247), (260, 244), (590, 267), (1000, 291)],
    "m60b": [(165, 282), (260, 279), (590, 324), (800, 353), (1000, 381)],
    "m80a": [(155, 733), (210, 727), (480, 748), (990, 791)],
    "m80b": [(160, 745), (400, 791), (700, 850), (985, 907)],
    "m100a": [(1262, 262), (1330, 264), (1560, 288), (2100, 363)],
    "m100b": [(1262, 272), (1330, 300), (1560, 368), (1830, 442), (2095, 517)],
    "m120a": [(1252, 731), (1310, 735), (1560, 777), (2090, 876)],
    "m120b": [(1252, 736), (1310, 760), (1560, 877), (1830, 990), (2085, 1101)],
}


def calibrate(m):
    a, b = H.nearest_run(m[600:900, 1115:1140].any(axis=1), 133)
    unit = 2.0 * (b - a + 1)
    c0, c1 = H.nearest_run(m[990:1012, 380:820].any(axis=0), 204)
    return (c1 - c0 + 1) / 2.0, unit


def start(m, name):
    """Left end of the pair: the first column with ink in the rows of the two records."""
    r = int(COURSES[name[:-1] + "a"][0][1])
    c = int(COURSES[name[:-1] + "a"][0][0])
    return c - 60 + int(np.where(m[r - 25:r + 45, c - 60:c + 60].any(axis=0))[0][0])


def record(image, name, at):
    m = H.ink(image)
    per_ms, unit = calibrate(m)
    c0 = start(m, name)
    f = H.follow(m, COURSES[name], half=10, reach=14)
    ref, out = None, []
    for t in at:
        c = c0 + t * per_ms
        got = f(c)
        if got is None:
            out.append({"x": t, "y": None, "note": "record not found here"})
            continue
        row, half = got
        ref = row if ref is None else ref
        v = (ref - row) / unit
        e = H.NATIVE / 2 + half / 2 + abs(ref - row) * 2 * H.NATIVE / unit
        out.append({"x": t, "y": v, "lo": v - e / unit, "hi": v + e / unit, "px": [float(c), row], "px_lo": row + e,
                    "px_hi": row - e, "note": f"record {name[-1]}"})
    return out
