# The 'membrane' action potential of Hodgkin & Huxley (1952d): eqn. (26) with I = 0 and the
# subsidiary eqns. (7), (15), (16), rate constants from eqns. (12), (13), (20), (21), (23), (24)
# (p. 518-519), all in the paper's own convention: V is the displacement of the membrane potential
# from rest, in mV, depolarization negative; currents are inward-positive, in uA/cm2; time in msec.
# The rate constants are for 6.3 degC and are scaled by Q10**((T - 6.3)/10) (p. 519).
#
# Initial state (p. 522): a short shock at t = 0 leaves V = -dep0 (dep0 the initial depolarization),
# with n, m, h at their resting (V = 0) steady-state values. The anode-break run (model
# hh_anode_break) uses simulate() with V and n, m, h all starting at their values for V = +30 mV.
#
# Measurements are those defined by the column heads of Table 4 (p. 527) and by the Table 5 caption
# (p. 533). The ionic fluxes use the independence principle as printed on p. 532:
#   Na outflux = I_Na / (exp((V - V_Na) F/RT) - 1),  K influx = -I_K / (exp((V_K - V) F/RT) - 1),
# the opposite flux being found by adding the net movement. F and R are the physical constants
# (the paper does not print the value of F/RT it used); T is the run's temperature.
#
# This file also holds the rate functions and integrator that the other HH models of this record
# load (they declare built_from: [hh_membrane]).
import math

import numpy as np
from scipy.integrate import solve_ivp

F = 96485.33212        # C/mol
R = 8.314462618        # J/(mol K)


def _lin(x, c):
    """c*x/(exp(x)-1) style term without the removable singularity at x = 0."""
    x = np.asarray(x, dtype=float)
    small = np.abs(x) < 1e-7
    xs = np.where(small, 1.0, x)
    return np.where(small, c * (1 - x / 2), c * xs / np.expm1(xs))


def rates(V):
    """alpha and beta (1/msec, 6.3 degC) of eqns. (12), (13), (20), (21), (23), (24)."""
    V = np.asarray(V, dtype=float)
    an = _lin((V + 10) / 10, 0.1)          # 0.01 (V+10) / (exp((V+10)/10) - 1)
    bn = 0.125 * np.exp(V / 80)
    am = _lin((V + 25) / 10, 1.0)          # 0.1 (V+25) / (exp((V+25)/10) - 1)
    bm = 4 * np.exp(V / 18)
    ah = 0.07 * np.exp(V / 20)
    bh = 1 / (np.exp((V + 30) / 10) + 1)
    return an, bn, am, bm, ah, bh


def steady(V):
    an, bn, am, bm, ah, bh = rates(V)
    return an / (an + bn), am / (am + bm), ah / (ah + bh)


def currents(p, V, n, m, h):
    INa = p["gNa"] * m ** 3 * h * (V - p["VNa"])
    IK = p["gK"] * n ** 4 * (V - p["VK"])
    Il = p["gl"] * (V - p["Vl"])
    return INa, IK, Il


def phi(p):
    return p["Q10"] ** ((p["T"] - 6.3) / 10)


def simulate(p, settings):
    q = phi(p)
    n0, m0, h0 = (float(x) for x in steady(p["V_cond"]))

    def f(t, y):
        V, n, m, h = y
        an, bn, am, bm, ah, bh = (float(x) for x in rates(V))
        INa, IK, Il = currents(p, V, n, m, h)
        return [-(INa + IK + Il) / p["CM"], q * (an * (1 - n) - bn * n),
                q * (am * (1 - m) - bm * m), q * (ah * (1 - h) - bh * h)]

    dt = float(settings.get("dt", 0.005))
    tmax = float(settings.get("t_max", 60.0))
    t_eval = np.arange(0.0, tmax + dt / 2, dt)
    s = solve_ivp(f, (0.0, tmax), [p["V0"], n0, m0, h0], method="LSODA", t_eval=t_eval,
                  rtol=float(settings.get("rtol", 1e-9)), atol=1e-11, max_step=dt)
    V, n, m, h = s.y
    dVdt = np.array([f(0, s.y[:, i])[0] for i in range(len(s.t))])
    return s.t, V, n, m, h, dVdt


def _peak(t, y):
    """Index and time of the maximum of y, the time refined by a parabola through three samples."""
    i = int(np.argmax(y))
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1], y[i], y[i + 1]
        den = a - 2 * b + c
        if den != 0:
            return i, float(t[i] + 0.5 * (a - c) / den * (t[i + 1] - t[i])), float(b - (a - c) ** 2 / (8 * den))
    return i, float(t[i]), float(y[i])


def _cross(t, y, level, i, j):
    return float(np.interp(level, [y[i], y[j]], [t[i], t[j]])) if y[j] != y[i] else float(t[j])


def features(p, t, V, n, m, h, dVdt, flux_start="stimulus"):
    """Table 4 and Table 5 measurements of one action potential (None where undefined)."""
    out = {}
    INa, IK, Il = currents(p, V, n, m, h)
    g = p["gNa"] * m ** 3 * h + p["gK"] * n ** 4 + p["gl"]
    dep = -V                                   # depolarization, plotted upwards in the paper
    ip, tp, hp = _peak(t, dep)
    out["height"] = hp
    _, tg, gp = _peak(t, g)
    out["g_peak"] = gp
    out["peak_interval"] = tg - tp
    out["max_rate"] = _peak(t, -dVdt)[2]       # mV/msec = V/sec
    below = np.where(dep[:ip] < 20)[0]
    if len(below) and below[-1] + 1 <= ip and dep[0] < 20:
        k = int(below[-1])
        out["rise"] = tp - _cross(t, dep, 20, k, k + 1)
    else:
        out["rise"] = None                     # the shock already exceeds 20 mV
    # crossings of the base line (V = 0) after the peak
    xs = []
    for k in range(ip, len(V) - 1):
        if (V[k] <= 0 < V[k + 1]) or (V[k] >= 0 > V[k + 1]) or (V[k] > 0 and V[k + 1] == 0):
            xs.append(_cross(t, V, 0.0, k, k + 1))
        if len(xs) == 3:
            break
    out["fall"] = xs[0] - tp if xs else None
    if len(xs) >= 2:
        sel = (t >= xs[0]) & (t <= xs[1])
        out["positive_amp"] = float(V[sel].max())
        out["positive_dur"] = xs[1] - xs[0]
    else:
        out["positive_amp"] = out["positive_dur"] = None
    # ionic movements (Table 5)
    if len(xs) == 3:
        if flux_start == "stimulus":
            t0 = 0.0
        else:                                  # V crosses a level on the way up (depolarization)
            level = {"zero": 0.0, "tenth_mV": -0.1}[flux_start]
            k = next(k for k in range(ip) if V[k] > level >= V[k + 1])
            t0 = _cross(t, V, level, k, k + 1)
        t1 = xs[2]
        Tk = p["T"] + 273.15
        FRT = F / (R * Tk) / 1000.0            # 1/mV
        na_out = INa / np.expm1((V - p["VNa"]) * FRT)
        k_in = -IK / np.expm1((p["VK"] - V) * FRT)
        na_in = INa + na_out
        k_out = k_in - IK
        sel = (t >= t0) & (t <= t1)
        tt = t[sel]
        n0, m0, h0 = (float(x) for x in steady(0.0))
        r = {}
        for key, arr in (("na_in", na_in), ("na_out", na_out), ("k_in", k_in), ("k_out", k_out)):
            r[key] = arr
        rest = {}
        INa0, IK0, _ = currents(p, 0.0, n0, m0, h0)
        rest["na_out"] = INa0 / math.expm1((0 - p["VNa"]) * FRT)
        rest["na_in"] = INa0 + rest["na_out"]
        rest["k_in"] = -IK0 / math.expm1((p["VK"] - 0) * FRT)
        rest["k_out"] = rest["k_in"] - IK0
        conv = 1e-9 / F * 1e12                 # (uA/cm2)*msec = nC/cm2 -> pmol/cm2
        for key in r:
            tot = float(np.trapezoid(r[key][sel], tt)) - rest[key] * (tt[-1] - tt[0])
            out[key] = tot * conv
        out["na_net"] = out["na_in"] - out["na_out"]
        out["k_net"] = out["k_out"] - out["k_in"]
    else:
        for key in ("na_in", "na_out", "na_net", "k_in", "k_out", "k_net"):
            out[key] = None
    return out


def run(inputs, settings):
    p = dict(inputs)
    p["V0"] = -p.pop("dep0")                   # the shock is given as a depolarization: V = -dep0
    p["V_cond"] = 0.0                          # n, m, h start at their resting values
    t, V, n, m, h, dVdt = simulate(p, settings)
    return features(p, t, V, n, m, h, dVdt, settings.get("flux_start", "stimulus"))
