# The HH (1952d) membrane of Appendix A (pp. 6-7), as printed:
#   C dV/dt = -(I_K + I_Na + I_L + I_stim)                                 (A1)
# with the rate functions of the appendix (V in mV, absolute, rest near -60 mV; rates in 1/ms; no
# temperature factor). Units: uF/cm^2, mS/cm^2, mV, ms, uA/cm^2 (mS*mV = uA).
#
# The printed sign puts I_stim with the ionic currents, so a positive pulse amplitude hyperpolarizes.
# `stim_sign` = -1 is the equation as printed; the variant hh_membrane_stim_sign uses +1.
#
# Reader's numerical choices (the paper states none): scipy's LSODA (stiff/non-stiff switching; the
# printed sign drives V far negative where the gates are stiff) with maximum step dt, rtol 1e-8,
# atol 1e-10, output on a uniform grid of step dt; the membrane starts at its resting steady state (I_stim = 0), found by bisection of the steady-state
# total ionic current; the pulse starts at t = 0 and lasts `dur`.
# Outputs: spikes are the shared spikes.spike_times / spike_peaks (an upward crossing of
# `spike_threshold`, re-armed 10 mV below it) during the pulse; V_peak the highest V during the pulse;
# V_undershoot the first spike's trough by spikes.spike_shapes (the lowest V from its peak to the next
# spike's threshold, or to the end of the pulse for a single spike); V_steady
# the mean V over the last `steady_window` ms of the pulse; t_cross the first time after the first
# peak at which V rises through Vx (linear interpolation); peak_times the times of the spike peaks
# (spikes.spike_peaks, refined by a parabola) after the first, by ordinal 2, 3, ...; V_after_peak the V at times
# `t_after` after the first peak (linear interpolation). Outputs that need a spike are None (or an
# empty curve) when there is none.
import math

from spikes import spike_peaks, spike_shapes, spike_times

PARAMS = ["C", "gK", "EK", "gNa", "ENa", "gL", "EL", "Vo"]


def _a_n(V):
    x = V + 50.0
    return 0.1 if abs(x) < 1e-7 else -0.01 * x / (math.exp(-0.1 * x) - 1.0)


def _a_m(V):
    x = V + 35.0
    return 1.0 if abs(x) < 1e-7 else -0.1 * x / (math.exp(-0.1 * x) - 1.0)


def rates(V, Vo):
    return (_a_n(V), 0.125 * math.exp(-(V + 60.0) / Vo),
            _a_m(V), 4.0 * math.exp(-(V + 60.0) / 18.0),
            0.07 * math.exp(-(V + 60.0) / 20.0), 1.0 / (math.exp(-0.1 * (V + 30.0)) + 1.0))


def i_ion(V, n, m, h, p):
    return (p["gK"] * n ** 4 * (V - p["EK"]) + p["gNa"] * m ** 3 * h * (V - p["ENa"])
            + p["gL"] * (V - p["EL"]))


def steady_gates(V, Vo):
    an, bn, am, bm, ah, bh = rates(V, Vo)
    return an / (an + bn), am / (am + bm), ah / (ah + bh)


def rest(p):
    f = lambda v: i_ion(v, *steady_gates(v, p["Vo"]), p)  # noqa: E731
    lo, hi = -90.0, -40.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def simulate(p, I, dur, dt, stim_sign):
    from scipy.integrate import solve_ivp

    V0 = rest(p)
    n0, m0, h0 = steady_gates(V0, p["Vo"])
    C, Vo = p["C"], p["Vo"]
    Is = -stim_sign * I  # enters as C dV/dt = -(I_ion + Is)

    def f(t, y):
        V, n, m, h = y
        an, bn, am, bm, ah, bh = rates(V, Vo)
        return [-(i_ion(V, n, m, h, p) + Is) / C, an * (1 - n) - bn * n, am * (1 - m) - bm * m, ah * (1 - h) - bh * h]

    N = int(round(dur / dt))
    ts = [k * dt for k in range(N + 1)]
    sol = solve_ivp(f, (0.0, ts[-1]), [V0, n0, m0, h0], method="LSODA", t_eval=ts, max_step=dt,
                    rtol=1e-8, atol=1e-10)
    return ts, [float(v) for v in sol.y[0]]


def _interp(ts, vs, t):
    if t < ts[0] or t > ts[-1]:
        return None
    dt = ts[1] - ts[0]
    i = min(int(t / dt), len(ts) - 2)
    w = (t - ts[i]) / dt
    return vs[i] + w * (vs[i + 1] - vs[i])


def features(ts, vs, Vx, settings):
    # Spikes, their peaks and the first spike's trough are the corpus's shared definitions
    # (shared/spikes.py: spike_times, spike_peaks, spike_shapes), at threshold `spike_threshold` and the
    # default hysteresis of 10 mV. The peak times are then refined within a sample by a parabola.
    thr = settings["spike_threshold"]
    n_sp = len(spike_times(ts, vs, threshold=thr))
    peaks = spike_peaks(ts, vs, threshold=thr)
    ptimes = []
    for i in peaks:
        if i == 0 or i == len(vs) - 1:
            ptimes.append(ts[i])
            continue
        y0, y1, y2 = vs[i - 1], vs[i], vs[i + 1]
        den = y0 - 2 * y1 + y2
        off = 0.5 * (y0 - y2) / den if den != 0 else 0.0
        ptimes.append(ts[i] + off * (ts[1] - ts[0]))
    dt = ts[1] - ts[0]
    win = max(1, int(round(settings["steady_window"] / dt)))
    out = {"n_spikes": float(n_sp), "V_peak": max(vs), "V_steady": sum(vs[-win:]) / win,
           "V_undershoot": None, "t_cross": None,
           "peak_times": {"x": [], "y": []}, "V_after_peak": {"x": [], "y": []}}
    if peaks:
        i0 = peaks[0]
        out["V_undershoot"] = spike_shapes(ts, vs, threshold=thr)[0]["v_trough"]
        for i in range(i0 + 1, len(vs)):
            if vs[i - 1] < Vx <= vs[i]:
                out["t_cross"] = ts[i - 1] + (Vx - vs[i - 1]) / (vs[i] - vs[i - 1]) * dt
                break
        out["peak_times"] = {"x": [float(k) for k in range(2, len(ptimes) + 1)],
                             "y": [t - ptimes[0] for t in ptimes[1:]]}
        xs = [float(t) for t in settings["t_after"]]
        out["V_after_peak"] = {"x": xs, "y": [_interp(ts, vs, ptimes[0] + t) for t in xs]}
    return out


def evaluate(inputs, settings, stim_sign):
    p = {k: inputs[k] for k in PARAMS}
    ts, vs = simulate(p, inputs["I"], inputs["dur"], settings["dt"], stim_sign)
    out = features(ts, vs, inputs["Vx"], settings)
    out["V_rest"] = vs[0]
    return out


def run(inputs, settings):
    return evaluate(inputs, settings, stim_sign=-1.0)
