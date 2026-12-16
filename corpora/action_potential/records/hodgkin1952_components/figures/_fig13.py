"""Fig. 13 (p. 17), rendered at 1800 dpi: shared calibration for panels A (ionic current) and
B (potassium conductance), which share one time axis.

Found in the image: the time axis (the darkest long row near the bottom) and its ticks (dark
runs standing up from it, every ~478 px); the dashed vertical line at the start of the pulse,
which marks the t = 0 tick; the left axis line, which is broken into an upper piece (panel A)
and a lower piece (panel B), and the ticks standing to its right. Labels matched by eye on the
page: time ticks 0, 1, ... 8 msec; panel A ticks, top to bottom, -0.3, -0.2, -0.1, 0 mA/cm2
(outward current up, as printed); panel B ticks, top to bottom, 6, 4, 2, 0 mmho/cm2.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

TICK = 20  # px a tick must stand off its axis line


def _band(sums, centre, frac=0.5, reach=30):
    b = [i for i in range(max(0, centre - reach), min(len(sums), centre + reach + 1)) if sums[i] > frac * sums[centre]]
    return min(b), max(b)


def setup(image, panel):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    # time axis: the darkest row in the lower fifth
    lo = int(0.8 * Hh)
    rows = d[lo:].sum(axis=1)
    ar = int(np.argmax(rows)) + lo
    r0, r1 = _band(d.sum(axis=1), ar)
    # left axis: the darkest column in the left fifth
    cols = d[:, :W // 5].sum(axis=0)
    ac = int(np.argmax(cols))
    c0, c1 = _band(d[:, :W // 5].sum(axis=0), ac)
    # t = 0: the darkest column right of the axis above the time axis (the long dashed line)
    cs = d[:r0 - 50, c1 + 100:W // 2].sum(axis=0)
    t0 = float(np.mean(np.nonzero(cs >= 0.97 * cs.max())[0])) + c1 + 100
    xt = [c for c in range(c1 + 50, W) if d[r0 - TICK:r0, c].all()]
    xg = [float(np.mean(g)) for g in C.group(xt) if len(g) <= 40]
    xp, xk = C.regular(xg + [t0], t0, C.step_guess(xg, 300, t0))
    ax, bx, misx = C.fit(xp, xk * 1.0)
    # pieces of the left axis line
    mid = (c0 + c1) // 2
    pieces = [(g[0], g[-1]) for g in C.group(list(np.nonzero(d[:r0 - 10, mid])[0])) if len(g) > 300]
    pieces.sort()
    top, bot = pieces[0] if panel == "A" else pieces[1]
    yt = [r for r in range(top, bot + 1) if d[r, c1 + 1:c1 + 1 + TICK].all()]
    yg = [float(np.mean(g)) for g in C.group(yt) if len(g) <= 40]
    labels = [-0.3, -0.2, -0.1, 0.0] if panel == "A" else [6.0, 4.0, 2.0, 0.0]
    if len(yg) != len(labels):
        raise ValueError("panel %s: found %d y ticks %s" % (panel, len(yg), yg))
    ay, by, misy = C.fit(np.array(yg), np.array(labels))
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": misy,
           "xticks": list(zip(xp.tolist(), xk.tolist())), "yticks": list(zip(yg, labels)),
           "t0_col": t0, "axis_row": (r0, r1), "axis_col": (c0, c1)}
    return fr, cal


def dashed_cols(fr, cal, r_lo, r_hi):
    """Columns of the vertical dashed lines (the start and end of the pulse) in rows r_lo..r_hi:
    columns right of the axis whose ink in those rows is at least 40% of the darkest one's."""
    d = fr.dark[r_lo:r_hi]
    c1 = cal["axis_col"][1]
    cs = d[:, c1 + 100:].sum(axis=0)
    cand = np.nonzero(cs >= 0.4 * cs.max())[0] + c1 + 100
    return [float(np.mean(g)) for g in C.group(list(cand), gap=3)]


def read_segments(image, at, panel, seeds, note):
    """seeds: {segment: (col, row)} for 'pre', 'pulse' and 'post' (crop px, roughly on the
    curve). A position before the first dashed line is read on 'pre', between the two on
    'pulse', after the second on 'post'; positions within 15 px of a dashed line are not read."""
    fr, cal = setup(image, panel)
    t0 = cal["t0_col"]
    paths = {k: C.trace(fr.dark, s, max_gap=10) for k, s in seeds.items()}
    # line thickness: the median run height along the pulse piece
    width = 2.0 * float(np.median([h for (_, h, amb) in paths["pulse"].values() if not amb]))
    out = []
    for x in at:
        col = (x - cal["bx"]) / cal["ax"]
        ci = int(round(col))
        if abs(col - t0) < 15:
            out.append({"x": float(x), "y": None, "note": "on the dashed line at t = 0"})
            continue
        if col < t0:
            seg = "pre"
        else:  # the pulse piece where its trace reaches, the piece after the pulse beyond it
            seg = "pulse" if ci in paths["pulse"] else "post"
        got = H.trace_reading(cal, fr, seeds[seg], [x], "%s, %s piece" % (note, seg), max_gap=10)
        o = got[0]
        if o.get("y") is not None:
            # where the curve runs into a dashed zero line or another stroke, the ink run is
            # thicker than the line: the interval then covers the whole run
            r = o["px"][1]
            runs = H.runs_in_col(fr.dark, ci, int(r - 80), int(r + 80))
            run = min(runs, key=lambda q: abs(q[0] + 0.5 - r)) if runs else None
            p = paths[seg]
            nb = [p[k][0] for k in (ci - 8, ci + 8) if k in p]
            slope = abs(nb[1] - nb[0]) / 16.0 if len(nb) == 2 else 0.0
            if run is not None and run[1] > 1.3 * width * (1 + slope * slope) ** 0.5:
                top, bot = run[0] + 0.5 - run[1] / 2.0, run[0] + 0.5 + run[1] / 2.0
                a, b = H.to_value(cal, ci, top)[1], H.to_value(cal, ci, bot)[1]
                m = abs(cal["ay"]) * cal["misy"]
                o["lo"], o["hi"] = min(a, b, o["lo"]) - m, max(a, b, o["hi"]) + m
                o["px_lo"], o["px_hi"] = top, bot
                o["note"] += "; merged with another stroke (%.0f px run), interval covers it" % run[1]
        out += got
    return H.finish(fr, out)
