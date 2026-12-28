"""Fig. 5a (p. 7): the foot of the seven records (prepulses to -52 ... -212 mv), from 2.5 ma/cm^2
down to where each can no longer be told from its neighbours.

Calibration is that of _fig5.py (Cal): time from the marks 0, 0.5 and 1.0 msec under the time
axis, current from the dashes labelled 10 and 5, both corrected for the tilt of the scan.

Method. At 2.5 ma/cm^2 the seven leftmost crossings after 0.15 msec are the seven records, in the
order of the labels (-52 first). Each is then followed downwards, one step of 0.0125 ma/cm^2
(about 3 px) at a time: on the row of that current, its crossing is the dark run that overlaps
the run of the step before (widened by 6 px). A record stops, and is not taken up again, at the
first step where its run is wider than 40 px (it has turned flat or run into another line) or is
also the run of another record (two records have met); and where a record stops with a
neighbour less than 25 px away, the neighbour stops with it (one has run into the other, and
the line below is no longer one record's). Below that the records cross each other
and the early transient, and are not read.

Each record is returned at the levels 2.5, 2.4, ... ma/cm^2 it reaches, as a point (time,
current). The interval is on the current: the time uncertainty (half the run, 1 px, the time
misfit and a quarter of the tilt correction) times the local slope of the record, plus the
current misfit and 1 px.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

TOP = 2.5       # ma/cm^2, where the first reading ends
STEP = 0.0125   # tracking step, ma/cm^2
PER = 8         # tracking steps per reported level (0.1 ma/cm^2)
WMAX = 40       # px, widest run taken as one clear line
GROW = 6        # px, how far a run may move between steps
NEAR = 25       # px, two records closer than this where one of them ends have met


def _run_at(cal, level, a0, b0, c_lo, c_hi):
    """The dark run on the row of `level` that overlaps [a0 - GROW, b0 + GROW], or None."""
    c0 = (a0 + b0) / 2
    r = int(round(cal.row_of(level, c0)))
    hits = []
    for a, b in _f.G.runs(cal.mask[r, c_lo:c_hi]):
        a, b = a + c_lo, b + c_lo
        if b >= a0 - GROW and a <= b0 + GROW:
            hits.append((a, b))
    if len(hits) != 1:
        return None, r
    return hits[0], r


def read(image, at):
    cal = _f.Cal(image)
    c_lo = int(round((0.15 - cal.ta) / cal.tb))
    c_hi = image.shape[1] - 5
    r0 = cal.row_of(TOP, (c_lo + c_hi) / 2)
    start = _f.crossings(cal, r0, c_lo, c_hi)
    if len(start) < 7:
        return [{"x": 0.0, "y": None, "note": f"{len(start)} crossings at {TOP} ma/cm^2, fewer than seven"}]
    cur = {k: start[k] for k in range(7)}
    path = {k: [] for k in range(7)}      # per record: (level, column, row, half width)
    why = {}
    j = 0
    while cur and j < 200:
        level = TOP - j * STEP
        got = {}
        for k, (a0, b0) in cur.items():
            run, r = _run_at(cal, level, a0, b0, c_lo, c_hi)
            if run is None:
                why[k] = "no single line continues it"
            elif run[1] - run[0] + 1 > WMAX:
                why[k] = "its line widens past 40 px (flat, or joined by another line)"
            else:
                got[k] = (run, r)
        runs = [g[0] for g in got.values()]
        for k in list(got):
            if runs.count(got[k][0]) > 1:
                why[k] = "it meets another record"
                del got[k]
        # a record that stops within NEAR px of a neighbour has run into it: the neighbour stops too
        for k in [k for k in cur if k not in got]:
            a0, b0 = cur[k]
            for n in (k - 1, k + 1):
                if n in got and got[n][0][0] - b0 < NEAR and a0 - got[n][0][1] < NEAR:
                    why[n] = f"the record {_f.LABELS[k]} mv runs into it"
                    del got[n]
        cur = {}
        for k, (run, r) in got.items():
            cur[k] = run
            c = (run[0] + run[1]) / 2
            path[k].append((level, c, float(cal.row_of(level, c)), (run[1] - run[0]) / 2))
        j += 1
    out = []
    for k in range(7):
        p = path[k]
        last = None
        for n in range(0, len(p), PER):
            level, c, r, half = p[n]
            lo_n, hi_n = max(0, n - 4), min(len(p) - 1, n + 4)
            if hi_n == lo_n:
                continue
            t = cal.t(c, r)
            t_a, t_b = cal.t(p[lo_n][1], p[lo_n][2]), cal.t(p[hi_n][1], p[hi_n][2])
            if t_a == t_b:
                continue
            slope = abs((p[lo_n][0] - p[hi_n][0]) / (t_a - t_b))
            d = slope * cal.dt(c, r, half) + cal.misi + abs(cal.ib)
            last = len(out)
            out.append({"x": float(t), "y": float(level), "lo": float(level - d), "hi": float(level + d),
                        "px": [float(c), float(r)],
                        "note": f"record {_f.LABELS[k]} mv: centre of its crossing of this level; interval: the time "
                                f"uncertainty times the slope ({slope:.1f} ma/cm^2 per msec), the current misfit and 1 px"})
        if last is not None and p:
            out[last]["note"] += f"; lowest level read for this record: below {p[-1][0]:.2f} ma/cm^2 {why.get(k, 'it is not followed')}"
    return out
