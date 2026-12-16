# Steady firing frequency of the Connor-Stevens model with ICa under a constant applied current (the FI
# curves of Figs. 1, 2A, 4B, 5A and the protocol of the Methods, p. 8):
#   Cm dV/dt = Iapp - gNa m^3 h (V - VNa) - gKd n^4 (V - VK) - gA a^3 b (V - VK)
#              - gCa mCa^2 (V - VCa) - gleak (V - Vleak)
#   dx/dt = (x_oo(V) - x) / tau_x(V) for x = m, h, n, a, b, mCa
# with the gating functions of ref. 3 (from cs_dic_slow) and mCa,oo, tau_mCa as printed.
# Protocol (Methods): start at V0 with every gating variable at its steady state at V0, hold Iapp
# constant. Integration: exponential (Rush-Larsen) step for the gates and forward Euler for V, step dt.
# Spike times come from the corpus's shared code, spikes.spike_times, with its defaults (upward crossing
# of 0 mV, 10 mV hysteresis). The frequency is spikes.steady_rate over the spikes after t_skip with
# skip = 0 (settings `rate_skip`: the transient is already removed by t_skip, so every interval after it
# counts), i.e. the number of intervals over their total duration; fewer than `min_spikes` (3) spikes
# after t_skip gives 0 Hz (no repetitive firing).
# Units: mV, ms, uA/cm^2, mS/cm^2, uF/cm^2; output in Hz.
import importlib.util
import math
from pathlib import Path

from spikes import spike_times, steady_rate

_spec = importlib.util.spec_from_file_location("drion2015_cs_dic_slow_for_fi", Path(__file__).parent.parent / "cs_dic_slow" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def trace(p, Iapp, V0, dt, t_max):
    """The membrane potential trace (t in ms, V in mV) from V0, gates at steady state."""
    hh, ia, mca = _cs.hh, _cs.ia, _cs.mca_inf
    g0, a0 = hh(V0, p), ia(V0)
    V = V0
    m, h, n = g0["m_inf"], g0["h_inf"], g0["n_inf"]
    a, b, c = a0["A_inf"], a0["B_inf"], mca(V0)
    gNa, gKd, gA, gCa, gL = p["gNa"], p["gKd"], p["gA"], p["gCa"], p["gleak"]
    VNa, VK, VCa, VL, Cm, tc = p["VNa"], p["VK"], p["VCa"], p["Vleak"], p["Cm"], p["tau_mCa"]
    ec = math.exp(-dt / tc)
    nsteps = int(round(t_max / dt))
    vs = [V]
    for _ in range(nsteps):
        g, q = hh(V, p), ia(V)
        m = g["m_inf"] + (m - g["m_inf"]) * math.exp(-dt / g["tau_m"])
        h = g["h_inf"] + (h - g["h_inf"]) * math.exp(-dt / g["tau_h"])
        n = g["n_inf"] + (n - g["n_inf"]) * math.exp(-dt / g["tau_n"])
        a = q["A_inf"] + (a - q["A_inf"]) * math.exp(-dt / q["tau_A"])
        b = q["B_inf"] + (b - q["B_inf"]) * math.exp(-dt / q["tau_B"])
        ci = mca(V)
        c = ci + (c - ci) * ec
        I = (gNa * m ** 3 * h * (V - VNa) + gKd * n ** 4 * (V - VK) + gA * a ** 3 * b * (V - VK)
             + gCa * c * c * (V - VCa) + gL * (V - VL))
        V = V + dt * (Iapp - I) / Cm
        vs.append(V)
    ts = [k * dt for k in range(nsteps + 1)]
    return ts, vs


def spikes_rate(p, I, s):
    """(number of spikes in the whole trace, steady rate in Hz after t_skip or None)."""
    t, v = trace(p, I, p["V0"], s["dt"], s["t_max"])
    times = spike_times(t, v, threshold=s.get("spike_threshold", 0.0))
    late = [x for x in times if x >= s["t_skip"]]
    if len(late) < s.get("min_spikes", 3):
        return len(times), None
    return len(times), 1000.0 * steady_rate(late, skip=s.get("rate_skip", 0))


def freq_at(p, I, s):
    r = spikes_rate(p, I, s)[1]
    return 0.0 if r is None else r


def _bisect(fun, lo, hi, tol):
    # fun(lo) is False, fun(hi) is True; returns the smallest hi found to within tol
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if fun(mid):
            hi = mid
        else:
            lo = mid
    return hi


def run(inputs, settings):
    """Features of the FI curve (Iapp scanned from the same initial state V0 at every current):
    I_th, the lowest current that gives repetitive firing (bisection to i_tol between i_lo and i_hi);
    f_min, the frequency at that current; I_level, the lowest current at which the frequency reaches
    the level f_level (bisection between I_th and i_hi). Assumes firing at i_hi and none at i_lo."""
    s = settings
    p = inputs
    if freq_at(p, s["i_lo"], s) > 0 or freq_at(p, s["i_hi"], s) <= 0:
        raise ValueError("the current range does not bracket the onset of firing")
    i_th = _bisect(lambda I: freq_at(p, I, s) > 0, s["i_lo"], s["i_hi"], s["i_tol"])
    f_min = freq_at(p, i_th, s)
    lvl = p["f_level"]
    if f_min >= lvl:
        i_lvl = i_th
    else:
        i_lvl = _bisect(lambda I: freq_at(p, I, s) >= lvl, i_th, s["i_hi"], s["i_tol"])
    return {"I_th": i_th, "f_min": f_min, "I_level": i_lvl}
