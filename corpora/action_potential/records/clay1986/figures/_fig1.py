"""Fig. 1 (p. 2): membrane currents during and after pulses of 4, 10, 20 and 60 ms. One crop holds panels A and B and
the time axis under B that serves both. Outward current is upward and positive. The zero of the time axis lies
before the pulse: a baseline is drawn from 0, and the pulse starts where it ends.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_clay", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_clay.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

A, B = 2680 / 2576, 2680 / 2464  # the seeds were noted on views reduced by these factors
DOWN = 1460  # panel B was viewed from this row on


def _a(pts):
    return [(c * A, r * A) for c, r in pts]


def _b(pts):
    return [(c * B, r * B + DOWN) for c, r in pts]


COURSES = {
    "A_step": _a([(545, 250), (585, 205), (650, 188), (750, 196), (900, 213), (1080, 233), (1300, 245), (1510, 254),
                  (1800, 259), (2065, 264)]),
    "A_4": _a([(577, 800), (585, 735), (600, 670), (630, 605), (690, 556), (770, 540), (870, 535)]),
    "A_10": _a([(740, 1000), (748, 900), (765, 790), (785, 700), (815, 625), (860, 578), (900, 558)]),
    "A_20": _a([(1015, 1110), (1025, 965), (1045, 830), (1070, 720), (1110, 630), (1160, 575), (1210, 552), (1300, 540),
                (1400, 533), (1490, 527)]),
    "A_60": _a([(2087, 1290), (2100, 1080), (2120, 930), (2145, 800), (2175, 700), (2215, 630), (2285, 567), (2350, 543),
                (2455, 530)]),
    "B_step": _b([(460, 162), (520, 145), (620, 153), (720, 164), (850, 172), (1100, 173), (1990, 173)]),
    "B_4": _b([(565, 725), (580, 610), (605, 500), (635, 415), (680, 335), (730, 278), (800, 240), (900, 215),
               (1000, 206)]),
    "B_10": _b([(722, 970), (742, 800), (775, 620), (810, 480), (850, 375), (900, 298), (960, 250), (1010, 228)]),
    "B_20": _b([(977, 1010), (1000, 830), (1035, 630), (1070, 485), (1120, 365), (1180, 283), (1250, 235), (1340, 207),
                (1435, 197)]),
    "B_60": _b([(1999, 990), (2020, 800), (2055, 600), (2090, 465), (2140, 350), (2190, 285), (2240, 243), (2300, 215),
                (2362, 202)]),
}
TAILS = ["4", "10", "20", "60"]


def calibrate(m, panel):
    x = H.Line(list(zip(H.ticks_x(m, (DOWN + 1315, DOWN + 1340), [436, 994, 1546, 2102]), [0, 20, 40, 60])))
    if panel == "A":
        y = H.Line(list(zip(H.ticks_y(m, (245, 275), [164, 566, 958, 1352]), [4, 0, -4, -8])))
    else:
        y = H.Line(list(zip(H.ticks_y(m, (250, 285), [DOWN + 200, DOWN + 594, DOWN + 986]), [0, -4, -8])))
    return x, y


def pulse_start(m, panel):
    """Column where the baseline before the pulse ends."""
    r = 562 if panel == "A" else DOWN + 201
    a, b = H.nearest_run(m[r - 8:r + 9, 420:496].sum(axis=0) >= 6, 35)
    return 420 + b


def _row(m, name, c):
    """Centre row and half-height of the record in one column: the run of ink nearest its course."""
    cs, rs = np.array(COURSES[name]).T
    want = np.interp(c, cs, rs)
    k = int(round(c))
    slope = abs(np.interp(c + 6, cs, rs) - np.interp(c - 6, cs, rs)) / 12
    run = H.nearest_run(m[:, k], want)
    if run is None or not run[0] - 20 - 12 * slope <= want <= run[1] + 20 + 12 * slope:
        return None
    return (run[0] + run[1]) / 2, (run[1] - run[0] + 1) / 2, slope


def record(image, name, at):
    m = H.ink(image)
    x, y = calibrate(m, name[0])
    out = []
    for t in at:
        c = float(x.pixel(t))
        got = _row(m, name, c)
        if got is None:
            out.append({"x": t, "y": None, "note": "record not found here"})
            continue
        row, half, slope = got
        # half the drawn line, the calibration, and one scanned pixel in time along the slope
        e = half / 2 + y.misfit + H.NATIVE / 2 * slope
        v = float(y.value(row))
        out.append({"x": t, "y": v, "lo": v - abs(y.b) * e, "hi": v + abs(y.b) * e, "px": [c, row], "px_lo": row + e,
                    "px_hi": row - e, "note": name})
    return out


def _first_points(m, panel):
    """(column, lowest row) of the first drawn point of each tail."""
    out = []
    for d in TAILS:
        c, r = COURSES[f"{panel}_{d}"][0]
        c, r = int(round(c)), int(round(r))
        rr, cc = np.where(m[r - 60:r + 60, c - 14:c + 15])
        low = rr.max()
        out.append((float(np.mean(cc[rr >= low - 8])) + c - 14, float(low + r - 60)))
    return out


def tail_starts(image, panel):
    """Depth below the zero tick of the first drawn point of each tail (inward counted positive), against the time
    from the start of the pulse."""
    m = H.ink(image)
    x, y = calibrate(m, panel)
    s = pulse_start(m, panel)
    out = []
    for (c, low), d in zip(_first_points(m, panel), TAILS):
        row = low - H.NATIVE / 2
        e = H.NATIVE + y.misfit
        v = -float(y.value(row))
        out.append({"x": round(float((c - s) * x.b), 1), "y": v, "lo": v - abs(y.b) * e, "hi": v + abs(y.b) * e,
                    "px": [c, row], "px_lo": row - e, "px_hi": row + e, "note": f"first drawn point, {d}-ms pulse"})
    return out


def step_ends(image, panel):
    """Current of the superimposed pulse records at the columns where the tails begin (for the longest pulse, the
    record's last column)."""
    m = H.ink(image)
    x, y = calibrate(m, panel)
    s = pulse_start(m, panel)
    out = []
    for (c, _), d in zip(_first_points(m, panel), TAILS):
        k, got = c, _row(m, f"{panel}_step", c)
        while got is None and c - k < 40:
            k -= 1
            got = _row(m, f"{panel}_step", k)
        row, half, slope = got
        e = half / 2 + y.misfit + H.NATIVE * slope
        v = float(y.value(row))
        out.append({"x": round(float((c - s) * x.b), 1), "y": v, "lo": v - abs(y.b) * e, "hi": v + abs(y.b) * e,
                    "px": [float(k), row], "px_lo": row + e, "px_hi": row - e, "note": f"end of the {d}-ms pulse"})
    return out
