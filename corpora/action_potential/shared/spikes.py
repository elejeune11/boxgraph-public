"""Spike features for the action potential corpus: one definition of each, imported by every record's
models (`from spikes import ...`), so two models differ only where their dynamics differ.

Everything takes plain lists (or arrays) of time t and membrane potential v, in any one consistent pair of
units; times come back in t's unit, potentials in v's, rates per unit of t. A record converts as it needs.
The definitions follow the usual electrophysiology conventions (as in the Allen Institute's feature
extraction, which Gouwens et al. 2018 and Teeter et al. 2018 use), each stated where it is defined, and
every choice a definition leaves open is an argument with its default printed here, so a record that
departs from a default says so in its model's settings.

Hodgkin and Huxley (1952) measure V as the displacement from rest with depolarization negative; a model in
that convention passes -V, or `polarity=-1`, so that a spike is a positive excursion here.
"""

from __future__ import annotations

import math


def _lists(t, v, polarity=1):
    t = [float(x) for x in t]
    v = [polarity * float(x) for x in v]
    if len(t) != len(v) or len(t) < 3:
        raise ValueError("t and v must be of one length, at least 3")
    if any(b <= a for a, b in zip(t, t[1:])):
        raise ValueError("t must increase")
    return t, v


def _cross(t0, v0, t1, v1, level):
    return t0 + (level - v0) * (t1 - t0) / (v1 - v0) if v1 != v0 else t0


def spike_peaks(t, v, threshold=0.0, hysteresis=10.0, polarity=1):
    """Indices of spike peaks: a spike is an upward crossing of `threshold` (default 0, in v's unit), its peak
    the largest v before v falls back below `threshold - hysteresis`. A crossing before the trace has been
    below that level once (a trace that starts depolarized) is not counted; a spike still above it when the
    trace ends is counted at its largest value so far."""
    t, v = _lists(t, v, polarity)
    low = threshold - hysteresis
    armed = v[0] < threshold
    peaks, cur = [], None
    for i, x in enumerate(v):
        if cur is None:
            if armed and x >= threshold:
                cur = i
        else:
            if x > v[cur]:
                cur = i
            if x < low:
                peaks.append(cur)
                cur = None
        if x < low:
            armed = True
    if cur is not None:
        peaks.append(cur)
    return peaks


def spike_times(t, v, threshold=0.0, hysteresis=10.0, polarity=1):
    """Times of the upward crossings of `threshold` that begin each spike of `spike_peaks`, interpolated
    linearly between samples."""
    t, vv = _lists(t, v, polarity)
    out = []
    for p in spike_peaks(t, v, threshold, hysteresis, polarity):
        i = p
        while i > 0 and vv[i - 1] >= threshold:
            i -= 1
        out.append(t[i] if i == 0 else _cross(t[i - 1], vv[i - 1], t[i], vv[i], threshold))
    return out


def interspike_intervals(times):
    """Intervals between successive spike times."""
    return [b - a for a, b in zip(times, times[1:])]


def firing_rate(times, t_start, t_end):
    """Spikes per unit time in [t_start, t_end): the count over the duration (the usual "average rate")."""
    if t_end <= t_start:
        raise ValueError("t_end must be after t_start")
    return sum(t_start <= x < t_end for x in times) / (t_end - t_start)


def steady_rate(times, skip=1):
    """The rate of repetitive firing: the reciprocal of the mean interval after the first `skip` intervals
    (default 1, so the first interval, often shorter, is left out). None with too few spikes."""
    isi = interspike_intervals(times)[skip:]
    return 1.0 / (sum(isi) / len(isi)) if isi else None


def first_rate(times):
    """The instantaneous rate of the first interval, 1 / (t2 - t1). None with fewer than two spikes."""
    return 1.0 / (times[1] - times[0]) if len(times) >= 2 else None


def adaptation_index(times):
    """The Allen adaptation index: the mean over successive pairs of intervals of
    (isi[n+1] - isi[n]) / (isi[n+1] + isi[n]); 0 for regular firing, positive when firing slows.
    None with fewer than three spikes."""
    isi = interspike_intervals(times)
    pairs = [(b - a) / (b + a) for a, b in zip(isi, isi[1:]) if a + b > 0]
    return sum(pairs) / len(pairs) if pairs else None


def _dvdt(t, v):
    return [(v[i + 1] - v[i]) / (t[i + 1] - t[i]) for i in range(len(v) - 1)]


def spike_shapes(t, v, threshold=0.0, hysteresis=10.0, dvdt_fraction=0.05, polarity=1):
    """Per spike: its threshold, peak, half-height width and trough, as dicts with keys
    `t_threshold`, `v_threshold`, `t_peak`, `v_peak`, `width`, `v_trough`, `t_trough`.

    - threshold: going back from the steepest upstroke before the peak, the last sample where dV/dt is
      below `dvdt_fraction` (default 0.05) of that maximum (the Allen definition, per spike);
    - width: the time between the crossings, up and down, of the level halfway from threshold to peak;
    - trough: the lowest v between the peak and the next spike's threshold (or the end of the trace).
    Potentials are returned in the original sign convention (`polarity` is undone)."""
    t, vv = _lists(t, v, polarity)
    dv = _dvdt(t, vv)
    peaks = spike_peaks(t, v, threshold, hysteresis, polarity)
    starts = []
    out = []
    for k, p in enumerate(peaks):
        lo = peaks[k - 1] if k else 0
        seg = range(lo, min(p, len(dv)))
        if not seg:
            continue
        imax = max(seg, key=lambda i: dv[i])
        target = dvdt_fraction * dv[imax]
        j = imax
        while j > lo and dv[j] >= target:
            j -= 1
        starts.append(j)
        half = (vv[j] + vv[p]) / 2
        a = p
        while a > j and vv[a] > half:
            a -= 1
        b = p
        while b < len(vv) - 1 and vv[b] > half:
            b += 1
        width = None
        if vv[a] <= half < vv[a + 1] and b > p and vv[b] <= half:
            t_up = _cross(t[a], vv[a], t[a + 1], vv[a + 1], half)
            t_down = _cross(t[b - 1], vv[b - 1], t[b], vv[b], half)
            width = t_down - t_up
        out.append({"t_threshold": t[j], "v_threshold": polarity * vv[j], "t_peak": t[p], "v_peak": polarity * vv[p],
                    "width": width})
    for k, s in enumerate(out):
        p = peaks[k]
        end = starts[k + 1] if k + 1 < len(starts) else len(vv) - 1
        seg = range(p, max(end, p) + 1)
        i = min(seg, key=lambda i: vv[i])
        s["t_trough"], s["v_trough"] = t[i], polarity * vv[i]
    return out


def rheobase(currents, counts):
    """The smallest current in a sweep that gives at least one spike, or None. `counts[i]` is the number of
    spikes at `currents[i]`."""
    hits = sorted(c for c, n in zip(currents, counts) if n >= 1)
    return hits[0] if hits else None


def fi_slope(currents, rates):
    """The least-squares slope of rate against current over the currents that give repetitive firing (rate
    not None), as the Allen features take it. None with fewer than two such currents."""
    pts = sorted((c, r) for c, r in zip(currents, rates) if r is not None)
    if len(pts) < 2:
        return None
    n = len(pts)
    mx = sum(c for c, _ in pts) / n
    my = sum(r for _, r in pts) / n
    sxx = sum((c - mx) ** 2 for c, _ in pts)
    return sum((c - mx) * (r - my) for c, r in pts) / sxx if sxx > 0 else None


def excitability_class(currents, counts, rates, low=0.1, high=0.3):
    """Hodgkin's (1948) class of excitability from an f-I sweep, or None when the sweep cannot decide.

    `counts[i]` is the number of spikes and `rates[i]` the rate of repetitive firing (None if it does not
    fire repetitively) at `currents[i]`, in increasing current. Hodgkin's definitions: class 1 fires
    repetitively at rates that can be made arbitrarily low near threshold; class 2 begins repetitive
    firing at a rate that does not go below a fairly high value; class 3 gives one spike (or a few) but no
    repetitive firing in the range tested.

    The rule: no current with repetitive firing but at least one with a spike -> "class 3". Otherwise take
    the onset rate (the rate at the lowest current with repetitive firing) as a fraction of the highest
    rate in the sweep: at most `low` (default 0.1) -> "class 1"; at least `high` (default 0.3) -> "class 2";
    in between -> None (too near the boundary for the sweep to decide; a finer sweep near onset may). With no
    spike at all, None."""
    pts = sorted(zip(currents, counts, rates), key=lambda x: x[0])
    if not any(n >= 1 for _, n, _ in pts):
        return None
    rep = [(c, r) for c, _, r in pts if r is not None and r > 0]
    if not rep:
        return "class 3"
    onset = rep[0][1]
    top = max(r for _, r in rep)
    frac = onset / top if top > 0 else math.inf
    if frac <= low:
        return "class 1"
    if frac >= high:
        return "class 2"
    return None
