# One neuron of Eqs. (1)-(3) under a step of dc current, with the quadratic of Eq. (1) written
# 0.04 v^2 + k1 v + k0 (the printed 5 and 140, or the alternative 4.1 and 108 of p. 3). Forward Euler
# with step dt (ms), starting at the stable rest of I = 0 (u = b v) and stepped to I at t = 0; v in mV.
# Every spike is drawn up to v_peak before the reset to c, as the Fig. 3 caption says the paper's
# plots do ("equalized at +30 mV by resetting v first to +30 mV and then to c"), so the recorded trace
# is the paper's drawn trace.
#
# Spike features come from the corpus's shared code (spikes.py) with its defaults, on that trace: a
# spike is an upward crossing of 0 mV, ended when v falls below -10 mV; rate_first is first_rate,
# rate_steady is steady_rate (skip=1), adaptation is adaptation_index, all over the whole run.
#
# The label `pattern` is one of the cortical classes of Section III, by a rule written from the
# paper's words, with every threshold a setting:
#   - a "gap" is an interval at least gap_ratio times the one before it (an abrupt pause after
#     closely spaced spikes, as against the gradual slowing of adaptation);
#   - CH ("stereotypical bursts of closely spaced spikes"): two or more gaps, every group of spikes
#     before a gap having two or more spikes (repeated bursts);
#   - IB ("a stereotypical burst of spikes followed by repetitive single spikes"): exactly one gap,
#     after an initial group of two or more spikes, and at least two spikes after it with no further gap;
#   - otherwise the train is tonic; it adapts ("a few spikes with short interspike period and then the
#     period increases") when its last interval is at least adapt_ratio times its first:
#       not adapting -> FS ("practically without any adaptation");
#       adapting, steady_rate >= fast_rate_hz -> LTS ("high-frequency trains ... with a noticeable
#       spike frequency adaptation"); adapting and slower -> RS ("it never becomes too fast").
#   - None with fewer than min_spikes spikes, or a pattern the rule does not cover.
import math

from spikes import adaptation_index, first_rate, interspike_intervals, spike_times, steady_rate


def simulate(a, b, c, d, current, vpeak, k1, k0, dt, t_max):
    p = k1 - b
    disc = p * p - 4 * 0.04 * k0
    v = (-p - math.sqrt(disc)) / (2 * 0.04) if disc >= 0 else c
    u = b * v
    ts, vs = [0.0], [v]
    n = int(round(t_max / dt))
    for k in range(n):
        dv = 0.04 * v * v + k1 * v + k0 - u + current
        du = a * (b * v - u)
        v, u = v + dt * dv, u + dt * du
        if not math.isfinite(v):
            return None
        if v >= vpeak:
            ts.append((k + 1) * dt)
            vs.append(vpeak)  # drawn at the apex, then reset at the same step
            ts.append((k + 1) * dt + dt * 1e-3)
            v, u = c, u + d
            vs.append(v)
        else:
            ts.append((k + 1) * dt)
            vs.append(v)
    return ts, vs


def pattern(times, s):
    if len(times) < int(s["min_spikes"]):
        return None
    isi = interspike_intervals(times)
    gaps = [i for i in range(1, len(isi)) if isi[i] >= s["gap_ratio"] * isi[i - 1]]
    if len(gaps) >= 2:
        # spikes in each group between gaps: the first group is spikes 0..gaps[0], and so on
        sizes = [gaps[0] + 1] + [g - h for h, g in zip(gaps, gaps[1:])]
        return "CH" if all(n >= 2 for n in sizes) else None
    if len(gaps) == 1:
        after = len(times) - (gaps[0] + 1)
        return "IB" if after >= 2 else None
    if isi[-1] < s["adapt_ratio"] * isi[0]:
        return "FS"
    r = steady_rate(times)
    if r is None:
        return None
    return "LTS" if r * 1000.0 >= s["fast_rate_hz"] else "RS"


def run(inputs, settings):
    out = simulate(inputs["a"], inputs["b"], inputs["c"], inputs["d"], inputs["I"], inputs["v_peak"],
                   inputs["k1"], inputs["k0"], float(settings["dt"]), float(settings["t_max"]))
    if out is None:
        return {"rate_first": None, "rate_steady": None, "adaptation": None, "n_spikes": None, "pattern": None}
    times = spike_times(*out)
    rf, rs = first_rate(times), steady_rate(times)
    return {"rate_first": None if rf is None else 1000.0 * rf,
            "rate_steady": None if rs is None else 1000.0 * rs,
            "adaptation": adaptation_index(times),
            "n_spikes": float(len(times)),
            "pattern": pattern(times, settings)}
