"""Hodgkin's (1948) class of excitability of a model that can be run at any current, one definition for the
action potential corpus (`from excitability import excitability_sweep`). Rates already in hand, such as those a paper
prints, are classed by `spikes.excitability_class`; the label given there depends on the currents of the sweep, and
the one given here does not."""

from __future__ import annotations

import math

from spikes import interspike_intervals


def sustained(times, duration, min_spikes=4, end_gap=1.5):
    """Whether spikes at `times` (from the start of a step) are repetitive firing that lasts as long as the step
    does: at least `min_spikes` (default 4), and a gap from the last spike to the end of the step of at most
    `end_gap` (default 1.5) times the last interval. A train that dies out is not sustained."""
    if len(times) < max(min_spikes, 2):
        return False
    return duration - times[-1] <= end_gap * (times[-1] - times[-2])


def _threshold(test, lo, hi, tol):
    """The lowest current passing `test`, by bisection between lo (fails) and hi (passes), to `tol` parts of the
    current itself (of the bracket, where the threshold is nearer zero than that)."""
    floor = hi - lo
    while hi - lo > tol * max(abs(hi), 1e-3 * floor):
        mid = 0.5 * (lo + hi)
        if mid in (lo, hi):
            break
        if test(mid):
            hi = mid
        else:
            lo = mid
    return hi


def excitability_sweep(fire, currents, duration, low=0.1, high=0.3, span=2.5, rel_tol=1e-5, min_spikes=4, end_gap=1.5):
    """Hodgkin's (1948) class of excitability of a model that can be run at any current.

    `fire(I)` gives the spike times, from the start of a step of current I that lasts `duration`, or the pair
    (times, end) when the run was stopped at `end`, before `duration`. `currents` brackets the thresholds: it says
    over what range to look, and does not otherwise set the label. (A window of firing narrower than its steps can
    be missed.) What Hodgkin's words leave open is settled like this:

    - Repetitive firing is `sustained` firing: a train that dies out during the step does not count.
    - The rheobase (lowest current with a spike) and the onset (lowest current with sustained firing) are found by
      bisection, to `rel_tol` (default 1e-5) of the threshold itself. The onset rate is the rate at the onset.
    - The top rate is the highest sustained rate between the onset and `span` times the onset current (default 2.5,
      the strongest current, in rheobases, of Hodgkin's own example of class 3), at 9 evenly spaced currents. An
      onset at or below zero current has no such multiple, and the end of `currents` is used.
    - Class 1 (rates "arbitrarily low"): the onset rate is at most `low` (default 0.1) of the top rate; class 2 (no
      rate below a fairly high value): at least `high` (default 0.3).
    - Class 3: a spike at some current and sustained firing at none, over a range that reaches `span` rheobases.

    The class is None, and `why` says so, where these do not decide: no spike; firing already at the lowest current;
    a fraction between `low` and `high`; a range that ends before `span` times the onset or rheobase; or an onset rate
    no higher than min_spikes / duration and not at most `low` of the top. If the first spike comes
    within one interval of the start, the spikes needed then only just fit in the step, and a lower rate could
    not have been seen. A neuron whose rate falls to zero only very near its onset (as the inverse logarithm of
    the distance) can so be left without a label. Whether the interval is still growing at the onset was tried as a
    test for it and does not serve: within a run of any practical length, trains that start at a finite rate from
    beside an unstable cycle grow in the same proportion.

    Returns a dict: class, why, rheobase, onset_current, onset_over_rheobase (above 1 there is a range of currents
    that gives spikes but no sustained firing; None where the rheobase is not positive), onset_rate, top_rate,
    top_current. Rates are per unit of time."""
    grid = sorted({float(c) for c in currents})
    if len(grid) < 2:
        raise ValueError("currents must hold at least two values")
    seen = {}

    def at(i):
        if i not in seen:
            got = fire(i)
            times, end = got if isinstance(got, tuple) else (got, duration)
            times = [float(x) for x in times]
            isi = interspike_intervals(times)[-3:]
            seen[i] = (len(times), len(isi) / sum(isi) if sustained(times, end, min_spikes, end_gap) else None)
        return seen[i]

    def spikes(i):
        return at(i)[0] >= 1

    def fires(i):
        return at(i)[1] is not None

    out = dict.fromkeys(("class", "why", "rheobase", "onset_current", "onset_over_rheobase", "onset_rate",
                         "top_rate", "top_current"))
    k = next((j for j, c in enumerate(grid) if spikes(c)), None)
    if k is None:
        return {**out, "why": "no spike at any current of the range"}
    if k == 0:
        return {**out, "why": "a spike already at the lowest current of the range"}
    rheo = out["rheobase"] = _threshold(spikes, grid[k - 1], grid[k], rel_tol)
    m = next((j for j, c in enumerate(grid) if fires(c)), None)
    if m is None:
        if rheo > 0 and grid[-1] < span * rheo:
            return {**out, "why": f"no sustained firing, but the range ends before {span:g} times the rheobase"}
        return {**out, "class": "class 3"}
    onset = out["onset_current"] = _threshold(fires, grid[m - 1], grid[m], rel_tol)
    if rheo > 0:
        out["onset_over_rheobase"] = onset / rheo
    f_on = out["onset_rate"] = at(onset)[1]
    end = span * onset if onset > 0 else grid[-1]
    if end > grid[-1]:
        return {**out, "why": f"the range ends before {span:g} times the onset current"}
    tested = [onset + (end - onset) * j / 8 for j in range(8)] + [end]
    f_top, i_top = max((at(c)[1] or 0.0, c) for c in tested)
    out["top_rate"], out["top_current"] = f_top, i_top
    part = f_on / f_top if f_top > 0 else math.inf
    if part <= low:
        return {**out, "class": "class 1"}
    if f_on <= 1.001 * min_spikes / duration:  # the onset is known to rel_tol only
        return {**out, "why": "the step is too short to show a rate lower than the one at the onset"}
    if part >= high:
        return {**out, "class": "class 2"}
    return {**out, "why": f"the onset rate is between {low:g} and {high:g} of the top rate"}
