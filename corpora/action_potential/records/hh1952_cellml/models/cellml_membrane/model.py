# Port (our code) of the whole of hodgkin_huxley_1952.cellml, run with the file's own stimulus protocol.
#   membrane            lines 68-131   dV/dt = -(-i_Stim + i_Na + i_K + i_L) / Cm,
#                                      i_Stim = I_stim for t_on <= time <= t_off, else 0
#   sodium_channel      lines 132-171  E_Na = E_R + ENa_off; i_Na = g_Na m^m_pow h (V - E_Na)
#   m and h gates       lines 172-354  dm/dt = alpha_m (1 - m) - beta_m m, likewise h
#   potassium_channel   lines 355-392  E_K = E_R - EK_off; i_K = g_K n^n_pow (V - E_K)
#   n gate              lines 393-486  dn/dt = alpha_n (1 - n) - beta_n n
#   leakage_current     lines 487-518  E_L = E_R + EL_off; i_L = g_L (V - E_L)
# with the rate equations of cellml_rates (loaded from there). Initial values: V, m, h, n as the file
# writes them (lines 69, 173, 270, 394). Simulation metadata (line 596): end 30 ms, maximum step 0.1 ms.
# The integrator (LSODA, scipy) and the measurements are ours.
#
# Measurements: those of Table 4 and Table 5 of hodgkin1952d, taken in the paper's convention: the
# displacement from rest is V_p = -(V - E_R) (depolarization negative), and time is counted from the
# stimulus (the file's t_on, or the shock in cellml_shock). The response label uses the corpus's shared
# spike count (spikes.spike_peaks) on V itself, with the level `threshold` mV above E_R.
import importlib.util
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from spikes import spike_peaks

_spec = importlib.util.spec_from_file_location("cellml_rates_core", Path(__file__).parent.parent / "cellml_rates" / "model.py")
R_ = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R_)

F = 96485.33212        # C/mol
RGAS = 8.314462618     # J/(mol K)


def reversals(p):
    return p["E_R"] + p["ENa_off"], p["E_R"] - p["EK_off"], p["E_R"] + p["EL_off"]


def currents(p, V, m, h, n):
    ENa, EK, EL = reversals(p)
    iNa = p["g_Na"] * m ** p["m_pow"] * h * (V - ENa)
    iK = p["g_K"] * n ** p["n_pow"] * (V - EK)
    iL = p["g_L"] * (V - EL)
    return iNa, iK, iL


def rhs(p, bn_sign, stim):
    def f(t, y):
        V, m, h, n = y
        am, bm, ah, bh, an, bn = R_.rates(p, V, bn_sign)
        iNa, iK, iL = currents(p, V, m, h, n)
        return [-(-stim(t) + iNa + iK + iL) / p["Cm"],
                am * (1 - m) - bm * m, ah * (1 - h) - bh * h, an * (1 - n) - bn * n]
    return f


def integrate(f, y0, t0, t1, dt, max_step, rtol):
    t_eval = np.arange(t0, t1 + dt / 2, dt)
    t_eval = t_eval[t_eval <= t1]
    s = solve_ivp(f, (t0, t1), y0, method="LSODA", t_eval=t_eval, rtol=rtol, atol=1e-11, max_step=max_step)
    return s.t, s.y


def simulate_file(p, settings, bn_sign):
    """The file's protocol: start at the file's initial values, square pulse I_stim on [t_on, t_off]."""
    stim = lambda t: p["I_stim"] if p["t_on"] <= t <= p["t_off"] else 0.0  # noqa: E731
    f = rhs(p, bn_sign, stim)
    dt, ms, rtol = float(settings["dt"]), float(settings["max_step"]), float(settings["rtol"])
    y0 = [p["V_init"], p["m_init"], p["h_init"], p["n_init"]]
    ta, ya = integrate(f, y0, 0.0, p["t_on"], dt, ms, rtol)
    tb, yb = integrate(f, list(ya[:, -1]), p["t_on"], p["t_off"], dt, min(ms, dt), rtol)
    tc, yc = integrate(f, list(yb[:, -1]), p["t_off"], float(settings["t_end"]), dt, ms, rtol)
    t = np.concatenate([ta, tb[1:], tc[1:]])
    y = np.concatenate([ya, yb[:, 1:], yc[:, 1:]], axis=1)
    return t, y, f, p["t_on"]


def simulate_shock(p, settings, bn_sign):
    """No current: the file's initial values are left to settle until t_on (the file's stimulus onset),
    then V is displaced instantaneously by dep0 (a short shock, as in hodgkin1952d p. 522)."""
    f = rhs(p, bn_sign, lambda t: 0.0)
    dt, ms, rtol = float(settings["dt"]), float(settings["max_step"]), float(settings["rtol"])
    y0 = [p["V_init"], p["m_init"], p["h_init"], p["n_init"]]
    ta, ya = integrate(f, y0, 0.0, p["t_on"], dt, ms, rtol)
    y1 = list(ya[:, -1])
    y1[0] += p["dep0"]
    tb, yb = integrate(f, y1, p["t_on"], p["t_on"] + float(settings["t_after"]), dt, ms, rtol)
    t = np.concatenate([ta, tb])
    y = np.concatenate([ya, yb], axis=1)
    return t, y, f, p["t_on"]


def _peak(t, y):
    i = int(np.argmax(y))
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1], y[i], y[i + 1]
        den = a - 2 * b + c
        if den != 0:
            return i, float(t[i] + 0.5 * (a - c) / den * (t[i + 1] - t[i])), float(b - (a - c) ** 2 / (8 * den))
    return i, float(t[i]), float(y[i])


def _cross(t, y, level, i, j):
    return float(np.interp(level, [y[i], y[j]], [t[i], t[j]])) if y[j] != y[i] else float(t[j])


def features(p, t_all, y_all, f, t0, settings, fluxes):
    out = {}
    k0 = int(np.where(np.isclose(t_all, t0))[0][-1])   # a shock's t0 appears twice: take the state after it
    # response label on the whole trace, the rest before the stimulus or shock included (for a shock the
    # state just before the jump is left out, so that time increases and the jump itself is a crossing)
    keep = np.ones(len(t_all), dtype=bool)
    if k0 > 0 and np.isclose(t_all[k0 - 1], t0):
        keep[k0 - 1] = False
    level = p["E_R"] + float(settings["threshold"])
    peaks = spike_peaks(list(t_all[keep]), list(y_all[0][keep]), threshold=level,
                        hysteresis=float(settings["hysteresis"]))
    out["response"] = "action potential" if peaks else "subthreshold response"
    # the Table 4 / 5 measurements, from the stimulus or shock on (after the jump of a shock)
    t = t_all[k0:] - t0
    V, m, h, n = (a[k0:] for a in y_all)
    Vp = -(V - p["E_R"])                       # the paper's V: displacement from rest, depolarization negative
    dVdt = np.array([f(0.0, [V[i], m[i], h[i], n[i]])[0] for i in range(len(t))])
    iNa, iK, iL = currents(p, V, m, h, n)
    g = p["g_Na"] * m ** p["m_pow"] * h + p["g_K"] * n ** p["n_pow"] + p["g_L"]
    dep = -Vp
    ip, tp, hp = _peak(t, dep)
    out["height"] = hp
    _, tg, gp = _peak(t, g)
    out["g_peak"] = gp
    out["peak_interval"] = tg - tp
    out["max_rate"] = _peak(t, dVdt)[2]        # mV/ms = V/s
    below = np.where(dep[:ip] < 20)[0]
    if len(below) and dep[0] < 20:
        k = int(below[-1])
        out["rise"] = tp - _cross(t, dep, 20, k, k + 1)
    else:
        out["rise"] = None
    xs = []
    for k in range(ip, len(Vp) - 1):
        if (Vp[k] <= 0 < Vp[k + 1]) or (Vp[k] >= 0 > Vp[k + 1]):
            xs.append(_cross(t, Vp, 0.0, k, k + 1))
        if len(xs) == 3:
            break
    out["fall"] = xs[0] - tp if xs else None
    if len(xs) >= 2:
        sel = (t >= xs[0]) & (t <= xs[1])
        out["positive_amp"] = float(Vp[sel].max())
        out["positive_dur"] = xs[1] - xs[0]
    else:
        out["positive_amp"] = out["positive_dur"] = None
    if not fluxes:
        return out
    keys = ("na_in", "na_out", "na_net", "k_in", "k_out", "k_net")
    if len(xs) < 3:
        out.update({k: None for k in keys})
        return out
    # independence-principle fluxes of hodgkin1952d p. 532 in the paper's sign convention (inward
    # current positive): I_p = -i. Excess over the resting movement, from the shock to the third
    # crossing of the base line, as in hh_membrane of that record. T is the paper's, not the file's.
    FRT = F / (RGAS * (p["T"] + 273.15)) / 1000.0
    ENa, EK, _ = reversals(p)
    VNa_p, VK_p = -(ENa - p["E_R"]), -(EK - p["E_R"])
    INa_p, IK_p = -iNa, -iK
    na_out = INa_p / np.expm1((Vp - VNa_p) * FRT)
    k_in = -IK_p / np.expm1((VK_p - Vp) * FRT)
    series = {"na_out": na_out, "na_in": INa_p + na_out, "k_in": k_in, "k_out": k_in - IK_p}
    am, bm, ah, bh, an, bn = R_.rates(p, p["E_R"], settings.get("_bn_sign", 1.0))
    m0, h0, n0 = am / (am + bm), ah / (ah + bh), an / (an + bn)
    iNa0, iK0, _ = currents(p, p["E_R"], m0, h0, n0)
    INa0, IK0 = -iNa0, -iK0
    rest = {"na_out": INa0 / math.expm1(-VNa_p * FRT)}
    rest["na_in"] = INa0 + rest["na_out"]
    rest["k_in"] = -IK0 / math.expm1(VK_p * FRT)
    rest["k_out"] = rest["k_in"] - IK0
    sel = (t >= 0.0) & (t <= xs[2])
    tt = t[sel]
    conv = 1e-9 / F * 1e12                     # (uA/cm2) ms = nC/cm2 -> pmol/cm2
    for key, arr in series.items():
        out[key] = float((float(np.trapezoid(arr[sel], tt)) - rest[key] * (tt[-1] - tt[0])) * conv)
    out["na_net"] = out["na_in"] - out["na_out"]
    out["k_net"] = out["k_out"] - out["k_in"]
    return out


def run_with(inputs, settings, bn_sign):
    p = dict(inputs)
    s = dict(settings)
    s["_bn_sign"] = bn_sign
    if s.get("protocol") == "shock":
        t, y, f, t0 = simulate_shock(p, s, bn_sign)
        return features(p, t, y, f, t0, s, fluxes=True)
    t, y, f, t0 = simulate_file(p, s, bn_sign)
    out = features(p, t, y, f, t0, s, fluxes=False)
    return {k: out[k] for k in ("response", "height", "g_peak", "max_rate", "rise", "peak_interval")}


def run(inputs, settings):
    return run_with(inputs, settings, 1.0)
