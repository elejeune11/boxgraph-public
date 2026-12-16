# Single-compartment cell of Eq. 1 with I_Na and I_Kd (Eq. 4, Traub and Miles kinetics) and the slow
# K+ current I_M (Yamada et al. kinetics), as printed in Sect. 2.2 (36 degC kinetics).
# The I_L (Reuveni et al.) and I_T (Destexhe et al.) gate functions are written here too, exactly as
# printed, so the low-threshold model (cell_held) can load them.
#
# Units inside: V in mV, t in ms, rates in 1/ms, conductances in mS/cm^2, currents in uA/cm^2,
# capacitance in uF/cm^2. Port units: L, d in um; Cm uF/cm^2; conductances mS/cm^2; E mV;
# tau_max ms; I in nA (converted to a density with the cylinder area pi d L).
#
# Protocol (the paper says only that the F/I relation was "computed identically as for the
# experiments"): the cell starts at its resting state (all gates at steady state at the most
# hyperpolarized stable zero of the steady-state current), a current step of amplitude I is switched
# on for t_pulse ms, spikes are found by the corpus's shared spikes.spike_times (upward crossings of
# v_spike = 0 mV, its default threshold, with its default hysteresis of 10 mV), and the outputs are
# 1/(first ISI) and 1/(second ISI) in Hz (0 if too few spikes fire during the pulse).
# Integration: exponential Euler for the gates and for V (the gates and V alternate), step dt.
import math

from spikes import interspike_intervals, spike_times


def _vtrap(x, y):
    """x / (exp(x/y) - 1), with its limit y at x = 0."""
    if abs(x / y) < 1e-6:
        return y * (1.0 - x / y / 2.0)
    return x / (math.exp(x / y) - 1.0)


# --- I_Na (Eq. 4) ---------------------------------------------------------
def am(v, VT):
    # -0.32 (V - VT - 13) / (exp[-(V - VT - 13)/4] - 1)
    return 0.32 * _vtrap(-(v - VT - 13.0), 4.0)


def bm(v, VT):
    # 0.28 (V - VT - 40) / (exp[(V - VT - 40)/5] - 1)
    return 0.28 * _vtrap(v - VT - 40.0, 5.0)


def ah(v, VT):
    return 0.128 * math.exp(-(v - VT - 17.0) / 18.0)


def bh(v, VT):
    return 4.0 / (1.0 + math.exp(-(v - VT - 40.0) / 5.0))


# --- I_Kd -----------------------------------------------------------------
def an(v, VT):
    # -0.032 (V - VT - 15) / (exp[-(V - VT - 15)/5] - 1)
    return 0.032 * _vtrap(-(v - VT - 15.0), 5.0)


def bn(v, VT):
    return 0.5 * math.exp(-(v - VT - 10.0) / 40.0)


# --- I_M ------------------------------------------------------------------
def p_inf(v):
    return 1.0 / (1.0 + math.exp(-(v + 35.0) / 10.0))


def tau_p(v, tau_max):
    return tau_max / (3.3 * math.exp((v + 35.0) / 20.0) + math.exp(-(v + 35.0) / 20.0))


# --- I_L (printed; not used by the runs of this record) ---------------------
def aq(v):
    # 0.055 (-27 - V) / (exp[(-27 - V)/3.8] - 1)
    return 0.055 * _vtrap(-27.0 - v, 3.8)


def bq(v):
    return 0.94 * math.exp((-75.0 - v) / 17.0)


def ar(v):
    return 0.000457 * math.exp((-13.0 - v) / 50.0)


def br(v):
    return 0.0065 / (math.exp((-15.0 - v) / 28.0) + 1.0)


# --- I_T ------------------------------------------------------------------
def s_inf(v, Vx):
    return 1.0 / (1.0 + math.exp(-(v + Vx + 57.0) / 6.2))


def u_inf(v, Vx):
    return 1.0 / (1.0 + math.exp((v + Vx + 81.0) / 4.0))


def tau_u(v, Vx):
    # as printed: (30.8 + (211.4 + exp[(V + Vx + 113.2)/5])) / (3.7 (1 + exp[(V + Vx + 84)/3.2]))
    return (30.8 + (211.4 + math.exp((v + Vx + 113.2) / 5.0))) / (3.7 * (1.0 + math.exp((v + Vx + 84.0) / 3.2)))


def _ss(a, b):
    return a / (a + b)


def area_cm2(L_um, d_um):
    return math.pi * (d_um * 1e-4) * (L_um * 1e-4)


def ionic_ss(v, p):
    """Steady-state ionic current density (uA/cm^2, outward positive) of the Na/Kd/M/leak(/T) cell."""
    m = _ss(am(v, p["VT"]), bm(v, p["VT"]))
    h = _ss(ah(v, p["VT"]), bh(v, p["VT"]))
    n = _ss(an(v, p["VT"]), bn(v, p["VT"]))
    i = p["gleak"] * (v - p["Eleak"])
    i += p["gNa"] * m ** 3 * h * (v - p["ENa"])
    i += p["gKd"] * n ** 4 * (v - p["EK"])
    i += p["gM"] * p_inf(v) * (v - p["EK"])
    if p.get("gT", 0.0):
        i += p["gT"] * s_inf(v, p["Vx"]) ** 2 * u_inf(v, p["Vx"]) * (v - p["ECa"])
    return i


def held_potential(p, i_density, v_lo=-120.0, v_hi=0.0, step=0.01):
    """Most hyperpolarized stable V where the steady-state ionic current equals the injected density."""
    f = lambda v: i_density - ionic_ss(v, p)  # noqa: E731  (dV/dt sign, times Cm)
    v = v_lo
    fv = f(v)
    while v < v_hi:
        w = v + step
        fw = f(w)
        if fv > 0 >= fw:  # dV/dt goes from + to -: a stable zero
            a, b = v, w
            for _ in range(60):
                c = 0.5 * (a + b)
                if f(c) > 0:
                    a = c
                else:
                    b = c
            return 0.5 * (a + b)
        v, fv = w, fw
    return float("nan")


def trace(p, I_nA, settings):
    """Membrane potential (mV) against time (ms) during a step of I_nA from rest, for t_pulse ms."""
    dt = float(settings.get("dt", 0.025))
    t_pulse = float(settings.get("t_pulse", 500.0))
    A = area_cm2(p["L"], p["d"])
    i_amp = I_nA * 1e-3 / A  # nA -> uA/cm^2
    v = held_potential(p, 0.0)
    VT = p["VT"]
    m = _ss(am(v, VT), bm(v, VT))
    h = _ss(ah(v, VT), bh(v, VT))
    n = _ss(an(v, VT), bn(v, VT))
    pp = p_inf(v)
    ts, vs = [0.0], [v]
    t = 0.0
    nsteps = int(round(t_pulse / dt))
    for _ in range(nsteps):
        # gates, exponential Euler at the current V
        a, b = am(v, VT), bm(v, VT)
        m = m + (a / (a + b) - m) * (1.0 - math.exp(-dt * (a + b)))
        a, b = ah(v, VT), bh(v, VT)
        h = h + (a / (a + b) - h) * (1.0 - math.exp(-dt * (a + b)))
        a, b = an(v, VT), bn(v, VT)
        n = n + (a / (a + b) - n) * (1.0 - math.exp(-dt * (a + b)))
        if p["gM"] > 0:
            pp = pp + (p_inf(v) - pp) * (1.0 - math.exp(-dt / tau_p(v, p["tau_max"])))
        # V, exponential Euler with the conductances fixed over the step
        gna = p["gNa"] * m ** 3 * h
        gk = p["gKd"] * n ** 4
        gm = p["gM"] * pp
        G = p["gleak"] + gna + gk + gm
        vinf = (p["gleak"] * p["Eleak"] + gna * p["ENa"] + (gk + gm) * p["EK"] + i_amp) / G
        v = vinf + (v - vinf) * math.exp(-dt * G / p["Cm"])
        t += dt
        ts.append(t)
        vs.append(v)
    return ts, vs


def simulate(p, I_nA, settings):
    """1/(first ISI) and 1/(second ISI) in Hz; spikes by the shared spikes.spike_times."""
    ts, vs = trace(p, I_nA, settings)
    times = spike_times(ts, vs, threshold=float(settings.get("v_spike", 0.0)))
    isi = interspike_intervals(times)
    f1 = 1000.0 / isi[0] if len(isi) >= 1 else 0.0
    f2 = 1000.0 / isi[1] if len(isi) >= 2 else 0.0
    return f1, f2


PARAMS = ["L", "d", "Cm", "gleak", "Eleak", "gNa", "ENa", "gKd", "EK", "VT", "gM", "tau_max"]


def run(inputs, settings):
    p = {k: float(inputs[k]) for k in PARAMS}
    f1, f2 = simulate(p, float(inputs["I"]), settings)
    return {"f1": f1, "f2": f2}
