# Eqns. (9) of Connor & Stevens (1971c), with the parameters of Table 1 for the exemplar cell:
#   I(t) = C dV/dt + sum_j gbar_j A_j^j B_j (V - V_j),   j = 1 L, 2 K, 3 I, 4 A
#   tau_Aj(V) dA_j/dt + A_j = A_j(V, oo),   tau_Bj(V) dB_j/dt + B_j = B_j(V, oo)
# The voltage dependences are the straight-line interpolations of Figs. 1-5, given as curves.
#
# Units: V in mV, t in ms, conductances in umho (uS), currents in nA, C in nF
# (uS * mV = nA; nA / nF = mV/ms).
#
# The figures give gbar_K A_K^2(V, oo) and gbar_A A_A^4(V, oo) as products (the paper did not
# separate gbar from A). Because A relaxes by a linear first-order equation, the conductance
# gbar A^j does not depend on how the product is split: with a = gbar^(1/j) A, a relaxes with the
# same tau toward (gbar A^j(V, oo))^(1/j) and gbar A^j = a^j. So the model integrates a directly.
# B_K is used as printed in Fig. 5 (normalized to equal gbar_K A_K^2 above 0 mV), as Table 1 says.
# Outside the range of a figure the curve is held at its end value. A line that ends on the
# x axis (setting `feet`: curve -> "left" or "right", the end that meets the axis) is taken as 0
# at that end and beyond it: a figure reading at the very end of such a line gives about half the
# line's width (an activation of about 0.01) instead of the 0 it is drawn at, and through
# gbar_I (V - V_I) that alone would be some 15 nA of inward current at rest.
#
# Integration: the rectangular (forward Euler) scheme the paper names, step dt.
# Rest: eqns. (9) solved with I = 0 for t_settle, from V = V_L with every gate at its steady
# state there (V_rest); a stimulus run then applies a step of current I from that state.
# Also reported: the stable zero of the steady-state current-voltage relation for I = 0
# (V_rest_stable), the most negative one if there are several.
#
# Spike features come from the corpus's shared code (spikes.py) with its defaults, on the trace
# recorded during the stimulus: a spike is an upward crossing of 0 mV, ended when V falls below
# -10 mV; f_first is first_rate (the reciprocal of the first interval, the paper's "reciprocal of
# the first interspike interval"); V_peak1 and peak_drop come from spike_peaks. The integration
# stops after n_spikes spikes by the same rule, only to keep runs short.

import bisect
import math
from array import array

from spikes import first_rate, spike_peaks, spike_times


def _table(curve, lo=-130.0, hi=70.0, step=0.01):
    xs, ys = curve["x"], curve["y"]
    pts = sorted(zip(xs, ys))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = int(round((hi - lo) / step)) + 1
    out = []
    for k in range(n):
        v = lo + k * step
        if v <= xs[0]:
            out.append(ys[0])
        elif v >= xs[-1]:
            out.append(ys[-1])
        else:
            i = bisect.bisect_right(xs, v)
            x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
            out.append(y0 + (y1 - y0) * (v - x0) / (x1 - x0))
    return out


def _foot(curve, end):
    pts = sorted(zip(curve["x"], curve["y"]))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if end == "left":
        ys[0] = 0.0
    else:
        ys[-1] = 0.0
    return {"x": xs, "y": ys}


def _curves(inputs, feet=None):
    lo, step = -130.0, 0.01
    names = ("tauAI", "tauBI", "AI3_inf", "BI_inf", "tauAK", "tauBK", "gKA2_inf", "BK_inf", "BA_inf", "gAA4_inf")
    feet = feet or {}
    t = {k: _table(_foot(inputs[k], feet[k]) if k in feet else inputs[k], lo, 70.0, step) for k in names}
    n = len(t["tauAI"]) - 1

    def at(name, v):
        u = (v - lo) / step
        if u <= 0:
            return t[name][0]
        if u >= n:
            return t[name][n]
        k = int(u)
        f = u - k
        tab = t[name]
        return tab[k] + (tab[k + 1] - tab[k]) * f

    return at


def _steady(at, v):
    """Steady-state gate values (as integrated: a_K = (gK A_K^2)^(1/2), a_A = (gA A_A^4)^(1/4))."""
    return (math.sqrt(max(at("gKA2_inf", v), 0.0)), at("BK_inf", v),
            max(at("AI3_inf", v), 0.0) ** (1.0 / 3.0), at("BI_inf", v),
            max(at("gAA4_inf", v), 0.0) ** 0.25, at("BA_inf", v))


def _ss_current(at, p, v):
    aK, bK, aI, bI, aA, bA = _steady(at, v)
    return (p["gL"] * (v - p["VL"]) + aK * aK * bK * (v - p["VK"]) + p["gI"] * aI ** 3 * bI * (v - p["VI"])
            + aA ** 4 * bA * (v - p["VA"]))


def _rest(at, p):
    """The stable zero (current rising through zero) of the steady-state I-V relation, I = 0,
    searched from -100 to +20 mV; if there are several, the most negative."""
    vs = [-100.0 + 0.05 * k for k in range(2401)]
    cur = [_ss_current(at, p, v) for v in vs]
    for k in range(len(vs) - 1):
        if cur[k] < 0.0 <= cur[k + 1]:
            a, b = vs[k], vs[k + 1]
            for _ in range(60):
                m = 0.5 * (a + b)
                if _ss_current(at, p, m) < 0.0:
                    a = m
                else:
                    b = m
            return 0.5 * (a + b)
    return float("nan")


def simulate(inputs, settings, I_stim, t_max, n_spikes=3, record=False):
    """Settle with I = 0 for t_settle from V = V_L (all gates at their steady states there), then
    apply the step of current I_stim for up to t_max, stopping after n_spikes spikes."""
    at = _curves(inputs, settings.get("feet"))
    p = {k: inputs[k] for k in ("C", "gL", "VL", "VK", "VI", "VA", "gI", "tauAA", "tauBA")}
    v_stable = _rest(at, p)
    v = p["VL"]
    state = [v, *_steady(at, v)]
    state, _, _, _ = _integrate(at, p, settings["dt"], state, 0.0, settings["t_settle"], 10**9, False)
    v_settled = state[0]
    state, crossings, peaks, trace = _integrate(at, p, settings["dt"], state, I_stim, t_max, n_spikes, record)
    return {"v_rest": v_settled, "v_stable": v_stable, "crossings": crossings, "peaks": peaks, "trace": trace}


def _integrate(at, p, dt, state, I_stim, t_max, n_spikes, record):
    v, aK, bK, aI, bI, aA, bA = state
    C, gL, VL, VK, VI, VA, gI = p["C"], p["gL"], p["VL"], p["VK"], p["VI"], p["VA"], p["gI"]
    tAA, tBA = p["tauAA"], p["tauBA"]
    nsteps = int(round(t_max / dt))
    crossings, peaks = [], []
    in_spike, vmax = False, -1e9
    trace = (array("d"), array("d"))
    t = -dt
    for k in range(nsteps):
        t = k * dt
        iK = aK * aK * bK * (v - VK)
        iI = gI * aI * aI * aI * bI * (v - VI)
        iA = aA * aA * aA * aA * bA * (v - VA)
        iL = gL * (v - VL)
        dv = (I_stim - iL - iK - iI - iA) / C
        aK_inf, bK_inf, aI_inf, bI_inf, aA_inf, bA_inf = _steady(at, v)
        aK += dt * (aK_inf - aK) / at("tauAK", v)
        bK += dt * (bK_inf - bK) / at("tauBK", v)
        aI += dt * (aI_inf - aI) / at("tauAI", v)
        bI += dt * (bI_inf - bI) / at("tauBI", v)
        aA += dt * (aA_inf - aA) / tAA
        bA += dt * (bA_inf - bA) / tBA
        v_new = v + dt * dv
        if record:
            trace[0].append(t)
            trace[1].append(v)
        if not in_spike and v < 0.0 <= v_new:
            crossings.append(t + dt * (0.0 - v) / (v_new - v))
            in_spike, vmax = True, v_new
        elif in_spike:
            vmax = max(vmax, v_new)
            if v_new < -10.0:
                peaks.append(vmax)
                in_spike = False
                if len(peaks) >= n_spikes:
                    v = v_new
                    break
        v = v_new
    if record:
        trace[0].append(t + dt)
        trace[1].append(v)
    return [v, aK, bK, aI, bI, aA, bA], crossings, peaks, trace


def run(inputs, settings):
    s = simulate(inputs, settings, inputs["I"], settings["t_max"], n_spikes=3, record=True)
    t, v = s["trace"]
    times = spike_times(t, v) if len(t) >= 3 else []
    peaks = [v[i] for i in spike_peaks(t, v)] if len(t) >= 3 else []
    f1 = first_rate(times)
    return {
        "V_rest": s["v_rest"],
        "V_rest_stable": s["v_stable"],
        "f_first": 1000.0 * f1 if f1 is not None else 0.0,
        "V_peak1": peaks[0] if peaks else float("nan"),
        "peak_drop": (peaks[0] - peaks[1]) if len(peaks) >= 2 else float("nan"),
    }
