# The five-branch membrane of the Appendix (p. 101):
#   I(t) = C dV/dt + gL(V - EL) + gNa m^3 h (V - ENa) + gK n^4 (V - EK) + gA A^3 B (V - EA)
# with tau_x dx/dt + x = x_oo for x = m, h, n, A, B. E_A = -75 mV is the battery the text gives the
# transient potassium branch (p. 102); the governing equation prints (V - EK) for it (see questions).
# The four-branch circuit of Fig. 7 is the same with gA = 0.
#
# Integration as the paper describes it (p. 83): a second-order modified Euler predictor-corrector
# (Heun) with a time increment of 25 us. The membrane starts at rest (all gates at their steady
# state, I = 0) and the constant stimulus current is switched on at t = 0.
# Spikes are those of the corpus's shared definition (shared/spikes.py, spike_times: an upward crossing
# of 0 mV, re-armed once V falls below -10 mV; batch 2 revision). The firing frequency is
# 1/(last interspike interval), spikes.steady_rate with all but the last interval skipped, with the train
# run until `n_spikes_freq` spikes have fired or t_max is reached; 0 if fewer than two fire.
# The spike count is the number of spikes within the first `t_count` ms.
# Units: mV, ms, uF/cm^2, mmho/cm^2 (= mS/cm^2), uA/cm^2.
import importlib.util
from pathlib import Path

from spikes import spike_times, steady_rate


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_hh = _load("hh_gates_shifted")
_ia = _load("ia_gates")

PARAMS = ["C", "gNa", "gK", "gA", "gL", "ENa", "EK", "EA", "EL", "MSHFT", "HSHFT", "NSHFT", "phi", "tn_factor"]


def steady(V, p):
    g = _hh.gates(V, p["MSHFT"], p["HSHFT"], p["NSHFT"], p["phi"], p["tn_factor"])
    a = _ia.ia(V)
    return g, a


def currents_ss(V, p):
    """Steady-state value of each ionic current at V (uA/cm^2, outward positive)."""
    g, a = steady(V, p)
    INa = p["gNa"] * g["m_inf"] ** 3 * g["h_inf"] * (V - p["ENa"])
    IK = p["gK"] * g["n_inf"] ** 4 * (V - p["EK"])
    IA = p["gA"] * a["A3_inf"] * a["B_inf"] * (V - p["EA"])
    IL = p["gL"] * (V - p["EL"])
    return {"I_Na": INa, "I_K": IK, "I_A": IA, "I_L": IL, "I_total": INa + IK + IA + IL}


def rest(p, lo=-110.0, hi=0.0, step=0.05):
    """The most negative potential at which the steady-state total current is zero and rising
    (a stable rest for the slow variables): found by scanning, then bisection."""
    f = lambda v: currents_ss(v, p)["I_total"]  # noqa: E731
    v0, f0 = lo, f(lo)
    n = int(round((hi - lo) / step))
    for k in range(1, n + 1):
        v1 = lo + k * step
        f1 = f(v1)
        if f0 < 0 <= f1:
            a, b = v0, v1
            for _ in range(80):
                c = 0.5 * (a + b)
                if f(c) < 0:
                    a = c
                else:
                    b = c
            return 0.5 * (a + b)
        v0, f0 = v1, f1
    raise ValueError("no rest potential in the scanned range")


def _derivs(y, p, I):
    V, m, h, n, A, B = y
    g, a = steady(V, p)
    Iion = (p["gL"] * (V - p["EL"]) + p["gNa"] * m ** 3 * h * (V - p["ENa"])
            + p["gK"] * n ** 4 * (V - p["EK"]) + p["gA"] * A ** 3 * B * (V - p["EA"]))
    return ((I - Iion) / p["C"], (g["m_inf"] - m) / g["tau_m"], (g["h_inf"] - h) / g["tau_h"],
            (g["n_inf"] - n) / g["tau_n"], (a["A_inf"] - A) / a["tau_A"], (a["B_inf"] - B) / a["tau_B"])


def simulate(p, I, dt, t_max, n_stop=None, t_min=0.0, record_at=None, threshold=0.0, hysteresis=10.0,
             derivs=None):
    """Heun integration from rest. Returns the spike times of the corpus's shared definition
    (spikes.spike_times: upward crossings of `threshold`, re-armed below `threshold - hysteresis`), and V at
    the times in record_at. Integration stops once `n_stop` spikes have begun, t >= t_min and every time in
    record_at is passed, or at t_max."""
    derivs = derivs or (lambda y: _derivs(y, p, I))
    V0 = rest(p)
    g, a = steady(V0, p)
    y = (V0, g["m_inf"], g["h_inf"], g["n_inf"], a["A_inf"], a["B_inf"])
    ts, vs = [0.0], [V0]
    rec = {}
    targets = sorted(record_at or [])
    ti = 0
    crossings = 0  # upward crossings: an upper bound on the shared count, so the shared count is checked only then
    nsteps = int(round(t_max / dt))
    for k in range(nsteps):
        t = k * dt
        k1 = derivs(y)
        yp = tuple(yi + dt * di for yi, di in zip(y, k1))
        k2 = derivs(yp)
        yn = tuple(yi + 0.5 * dt * (d1 + d2) for yi, d1, d2 in zip(y, k1, k2))
        while ti < len(targets) and targets[ti] <= t + dt + 1e-12:
            tt = targets[ti]
            rec[tt] = y[0] + (yn[0] - y[0]) * (tt - t) / dt
            ti += 1
        if y[0] < threshold <= yn[0]:
            crossings += 1
        y = yn
        ts.append((k + 1) * dt)
        vs.append(y[0])
        if n_stop is not None and crossings >= n_stop and t + dt >= t_min and ti >= len(targets):
            spikes = spike_times(ts, vs, threshold=threshold, hysteresis=hysteresis)
            if len(spikes) >= n_stop:
                return spikes, rec
    return spike_times(ts, vs, threshold=threshold, hysteresis=hysteresis), rec


def last_interval_rate(times):
    """The record's rate (q_rate_definition): the reciprocal of the last interspike interval of the
    spikes given, as spikes.steady_rate with every interval but the last skipped; 0 with fewer than two."""
    r = steady_rate(times, skip=max(len(times) - 2, 0))
    return r if r is not None else 0.0


def run(inputs, settings):
    p = {k: inputs[k] for k in PARAMS}
    dt = settings.get("dt", 0.025)
    t_max = settings.get("t_max", 4000.0)
    t_count = settings.get("t_count", 40.0)
    n_freq = settings.get("n_spikes_freq", 4)
    thr = settings.get("spike_threshold", 0.0)
    hyst = settings.get("spike_hysteresis", 10.0)
    spikes, _ = simulate(p, inputs["I"], dt, t_max, n_stop=n_freq, t_min=t_count, threshold=thr, hysteresis=hyst)
    freq = 1000.0 * last_interval_rate(spikes[:n_freq])
    count = sum(1 for s in spikes if s <= t_count)
    return {"freq": freq, "n_spikes": float(count)}
