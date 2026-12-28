"""Fig. 2 (p. 2): semilogarithmic tail currents. The time axis at the foot serves both panels; the vertical bar is
one natural log unit. No zero of the ordinate is printed, so every record is read relative to its own height at
the first position asked for.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_clay", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_clay.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

K = 2720 / 1556  # the seeds below were noted on a view reduced by this factor
COURSES = {
    "50a": [(136, 133), (200, 182), (355, 282), (520, 382), (632, 454), (770, 536), (908, 610), (1050, 675), (1190, 740),
            (1330, 785), (1470, 825)],
    "50b": [(131, 193), (260, 305), (415, 417), (520, 494), (632, 580), (770, 672), (908, 765), (1050, 838), (1190, 910),
            (1330, 955)],
    "50c": [(131, 262), (240, 370), (355, 468), (490, 583), (632, 703), (770, 813), (908, 905), (1050, 980)],
    "50d": [(131, 342), (240, 465), (340, 572), (430, 658), (520, 742), (600, 812), (690, 890), (770, 950)],
    "300a": [(112, 1303), (355, 1408), (632, 1530), (908, 1655), (1190, 1775), (1470, 1882)],
    "300b": [(110, 1412), (355, 1512), (632, 1628), (908, 1745), (1190, 1857), (1470, 1955)],
    "300c": [(108, 1516), (355, 1618), (632, 1745), (908, 1868), (1190, 1985), (1470, 2085)],
    "300d": [(105, 1614), (355, 1735), (632, 1862), (908, 1978), (1190, 2080), (1465, 2148)],
}


def calibrate(m):
    marks = []
    for c, t in zip([129, 619, 1105, 1587, 2078, 2564], [0, 2, 4, 6, 8, 10]):
        # the axis runs slightly downhill: take the tick just above the axis line at its own column
        foot = H.nearest_run(m[3900:4110, c - 30], 125 + (c - 129) * 31 / 2434)[0] + 3900 if c > 200 else \
            H.nearest_run(m[3900:4110, c + 40], 125)[0] + 3900
        band = m[foot - 28:foot - 8, c - 30:c + 31].mean(axis=0) > 0.6
        a, b = H.nearest_run(band, 30)
        marks.append((c - 30 + (a + b) / 2, t))
    bars = [H.nearest_run(m[2400:3100, c], 366) for c in (2578, 2582)]
    length = float(np.median([b - a + 1 for a, b in bars]))
    return H.Line(marks), length


def record(image, name, at):
    m = H.ink(image)
    x, unit = calibrate(m)
    f = H.follow(m, [(c * K, r * K) for c, r in COURSES[name]])
    ref, out = None, []
    for t in at:
        c = float(x.pixel(t))
        got = f(c)
        if got is None:
            out.append({"x": t, "y": None, "note": "record not found here"})
            continue
        row, half = got
        ref = row if ref is None else ref
        v = (ref - row) / unit
        # scanned pixel and scatter of the record, the bar's length to one scanned pixel, the time calibration
        e = H.NATIVE / 2 + half / 2 + abs(ref - row) * H.NATIVE / unit + x.misfit * 0.5
        out.append({"x": t, "y": v, "lo": v - e / unit, "hi": v + e / unit, "px": [c, row], "px_lo": row + e,
                    "px_hi": row - e, "note": f"record {name[-1]}"})
    return out
