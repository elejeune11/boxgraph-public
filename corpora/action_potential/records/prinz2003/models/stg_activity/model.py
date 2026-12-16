# Activity type of an STG model neuron, by the paper's own classification (Prinz, Billimoria & Marder
# 2003, p. 4-6, Figs. 1-3), computed from the simulation of stg_neuron (same equations, integrator,
# initial state and protocol: approach to steady state until 500 maxima or t_transient, then one
# window of t_measure whose stored extrema are classified).
#
# activity_type (the first classification, Fig. 1; p. 4):
#   silent             no voltage extrema;
#   tonically active   > 10 maxima and every intermaximum interval (IMI) within 1% of the average IMI;
#   bursting           > 10 maxima and a periodic sequence of k < n/2 IMIs, homologous intervals in
#                      consecutive periods differing by < 1%;
#   nonperiodic        > 10 maxima and neither of the two.
#   None with 1 to 10 maxima in the window (the paper simulates on until 100 maxima; not done here).
# activity_class (after the reclassifications, p. 5-6):
#   silent             as above;
#   spiking            tonically active with area under the peak (between -40 and -15 mV) < 0.4 mV s
#                      and peak > 0 mV;
#   one-spike burster  every other tonically active neuron;
#   bursting           a regular burster as above (one closed set: one-spike and irregular bursters,
#                      which the paper also counts as bursting, are their own labels here);
#   irregular burster  nonperiodic, but bursts of maxima with the time between consecutive burst onsets
#                      within 10% of the average period (stg_neuron's _irregular_burster rule);
#   irregular          every other nonperiodic neuron.
#   None for a tonically active neuron whose oscillation amplitude (each maximum minus its preceding
#   minimum) decreases monotonically: the paper simulates such a neuron on until it reaches its steady
#   state (a slowly damped silent neuron, p. 5), which this window does not.
# Extrema whose rise above the preceding minimum is below min_rise (mV) are dropped (reader's numerical
# choice, as in stg_fi: round-off ripple at a fixed point is not an extremum of the activity).
# No spike detection is involved: the paper classifies voltage maxima, which the shared spike code does
# not define, so the shared spikes module is not used here.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_stg_neuron_core", os.path.join(_here, "..", "stg_neuron", "model.py"))
N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(N)


def _filter(maxima, minima, min_rise):
    """Interleave the extrema in time and keep the maxima that rise more than min_rise above the
    preceding minimum (and the minima that precede a kept maximum)."""
    ev = sorted([(m[0], 1, m) for m in maxima] + [(m[0], 0, m) for m in minima])
    keep_max, keep_min = [], []
    low = None
    for _, kind, m in ev:
        if kind == 0:
            low = m
        else:
            if low is None or m[1] - low[1] > min_rise:
                keep_max.append(m)
                if low is not None:
                    keep_min.append(low)
            low = None
    return keep_max, keep_min


def classify(maxima, minima, settings):
    tol = float(settings.get("periodicity_tol", 0.01))
    area_limit = float(settings.get("area_limit", 0.4))       # mV s, p. 6
    peak_limit = float(settings.get("peak_limit", 0.0))       # mV, p. 6
    maxima, minima = _filter(maxima, minima, float(settings.get("min_rise", 1e-6)))
    n = len(maxima)
    if n == 0:
        return "silent", "silent"
    if n <= 10:
        return None, None
    f = N.features(maxima, minima, settings)
    tm = [m[0] for m in maxima]
    d = [tm[i + 1] - tm[i] for i in range(n - 1)]
    mean = sum(d) / len(d)
    if all(abs(x - mean) < tol * mean for x in d):
        amp = []
        for t, v, _ in maxima:
            prev = [w for (s, w) in minima if s < t]
            if prev:
                amp.append(v - prev[-1])
        if len(amp) > 2 and all(b < a for a, b in zip(amp, amp[1:])):
            return "tonically active", None
        if f["area"] is not None and f["peak"] is not None and f["area"] < area_limit and f["peak"] > peak_limit:
            return "tonically active", "spiking"
        return "tonically active", "one-spike burster"
    if f["regular"] == 1.0:
        return "bursting", "bursting"
    if f["regular"] == 0.0:
        return "nonperiodic", "irregular burster"
    return "nonperiodic", "irregular"


def run(inputs, settings):
    maxima, minima, _, _, _ = N.simulate(dict(inputs), settings)
    a_type, a_class = classify(maxima, minima, settings)
    return {"activity_type": a_type, "activity_class": a_class}
