# The squid axon membrane of Clay (2005), and the integrator every membrane model of this record uses.
#
#   dV/dt = -(I_K + I_Na + I_L + I_stim)/C                                                    (2)
#   I_K = gK' V n^x (exp((V - E_K)/kTq) - 1)/(exp(V/kTq) - 1)                                 (4)
#   I_Na = gNa' m^3 h (V - E_Na)                                                              (5)
#   dKs/dt = I_K/(theta F) - (Ks - Ko)/tau1 - (Ks - Ko)/(tau2 [1 + (Ks - Ko)/Kd]^3)           (6)
#   with E_K(t) = kTq ln(Ks/Ki) when accumulation is included, else the constant E_K.
# Rates (1/ms, V in mV), as printed on pp. 61-64 with no temperature factor:
#   a_n = -an_A (V + Va)/(exp(-an_k (V + Va)) - 1),        b_n = Ab exp(-(V + Vb)/Sb)
#   a_m = -am_A (V + am_V)/(exp(-am_k (V + am_V)) - 1),    b_m = bm_A exp(-(V + bm_V)/bm_S)
#   a_h = ah_A exp(-(V + ah_V)/ah_S),                      b_h = 1/(exp(-bh_k (V + bh_V)) + 1)
# with every constant an input.
# `shift` moves a_n and b_n together along the voltage axis (positive = hyperpolarizing).
#
# Sign of the stimulus: Eq. 2 adds I_stim to the ionic currents, which are outward positive, so a depolarizing
# pulse is an inward (negative) I_stim. The paper prints pulse amplitudes without a sign; the port I is that
# amplitude, positive for a depolarizing pulse, and I_stim = -I (question q_stim_sign).
#
# The reader's numerical choices: classical fourth-order Runge-Kutta with the fixed step dt; the membrane starts
# in its resting steady state (I_stim = 0, with Ks in its own balance), found by bisection; the pulse starts at
# t = 0. Spikes are the shared spikes.spike_peaks (upward crossing of 0 mV, re-armed 10 mV below).
# Units: mV, ms, uA/cm^2, mS/cm^2, uF/cm^2, mM, nm.
import math

from spikes import spike_peaks

FARADAY = 96485.33212  # C/mol


def lin(x, k):
    """x/(1 - exp(-k x)), 1/k at x = 0."""
    return 1.0 / k if abs(x) < 1e-7 else x / (1.0 - math.exp(-k * x))


def ghk(V, EK, k):
    if abs(V) < 1e-7:
        return k * (math.exp(-EK / k) - 1.0)
    return V * (math.exp((V - EK) / k) - 1.0) / (math.exp(V / k) - 1.0)


class NaHH:
    """m^3 h, Eq. 5. State [m, h]."""

    def __init__(self, p):
        self.g, self.E = p["gNa"], p["ENa"]
        self.c = [p[k] for k in ("am_A", "am_V", "am_k", "bm_A", "bm_V", "bm_S", "ah_A", "ah_V", "ah_S", "bh_V", "bh_k")]

    def rates(self, V):
        mA, mV, mk, nA, nV, nS, hA, hV, hS, kV, kk = self.c
        return (mA * lin(V + mV, mk), nA * math.exp(-(V + nV) / nS),
                hA * math.exp(-(V + hV) / hS), 1.0 / (math.exp(-kk * (V + kV)) + 1.0))

    def steady(self, V):
        am, bm, ah, bh = self.rates(V)
        return [am / (am + bm), ah / (ah + bh)]

    def current(self, V, s):
        return self.g * s[0] ** 3 * s[1] * (V - self.E)

    def deriv(self, V, s):
        am, bm, ah, bh = self.rates(V)
        return [am - (am + bm) * s[0], ah - (ah + bh) * s[1]]


class KNx:
    """Open fraction n^x. State [n]."""

    def __init__(self, p):
        shift = p.get("shift", 0.0)
        self.x, self.Va, self.Vb = p["x"], p["Va"] + shift, p["Vb"] + shift
        self.A, self.S, self.aA, self.ak = p["Ab"], p["Sb"], p["an_A"], p["an_k"]

    def rates(self, V):
        return self.aA * lin(V + self.Va, self.ak), self.A * math.exp(-(V + self.Vb) / self.S)

    def steady(self, V):
        a, b = self.rates(V)
        return [a / (a + b)]

    def open(self, s):
        return s[0] ** self.x

    def deriv(self, V, s):
        a, b = self.rates(V)
        return [a - (a + b) * s[0]]


class Membrane:
    """C, the K+ current law (ohmic Eq. 3 or GHK Eq. 4), accumulation, and any time-independent current."""

    def __init__(self, p, k, na, law="ghk", accumulation=False, background=None, fixed_p=False):
        self.p, self.k, self.na, self.law, self.acc = p, k, na, law, accumulation
        self.bg = background or (lambda V: p["gL"] * (V - p["EL"]))
        self.nk = None
        self.fixed_p = fixed_p            # scale gK' by Ks/Ko, so that the permeability is constant (the variants *_fixed_p)

    def i_k(self, V, o, Ks):
        p = self.p
        if self.law == "ohmic":
            return p["gK"] * o * (V - p["EK"])
        EK = p["kTq"] * math.log(Ks / p["Ki"]) if self.acc else p["EK"]
        g = p["gK"] * Ks / p["Ko"] if self.acc and self.fixed_p else p["gK"]
        return g * o * ghk(V, EK, p["kTq"])

    def d_ks(self, ik, Ks):
        if not self.acc:
            return 0.0
        p = self.p
        d = Ks - p["Ko"]
        # uA/cm^2 over nm and C/mol to mM/ms: 1e-6 A/cm^2 / (1e-7 cm) = 10 C/(s cm^3); /F in mol/(s cm^3) = 1e6 mM/s = 1e3 mM/ms
        return ik * 1e4 / (p["theta"] * FARADAY) - d / p["tau1"] - d / (p["tau2"] * (1.0 + d / p["Kd"]) ** 3)

    def steady_total(self, V):
        sk, sn = self.k.steady(V), self.na.steady(V)
        o = self.k.open(sk)
        Ks = self.p["Ko"] if self.acc else 0.0
        if self.acc:                      # the K+ balance, for Ks within half a Kd of Ko where uptake rises with Ks
            lo, hi = self.p["Ko"] - 0.5 * self.p["Kd"], self.p["Ko"] + 0.5 * self.p["Kd"]
            for _ in range(60):
                Ks = 0.5 * (lo + hi)
                if self.d_ks(self.i_k(V, o, Ks), Ks) > 0:
                    lo = Ks
                else:
                    hi = Ks
        return self.i_k(V, o, Ks) + self.na.current(V, sn) + self.bg(V), [V, Ks, *sk, *sn]

    def rest(self, start=-88.0, stop=-42.0, step=0.25):
        """The most negative steady state: total current rising through zero."""
        a = start
        while a < stop:
            if self.steady_total(a)[0] < 0 <= self.steady_total(a + step)[0]:
                b = a + step
                for _ in range(60):
                    m = 0.5 * (a + b)
                    if self.steady_total(m)[0] < 0:
                        a = m
                    else:
                        b = m
                return self.steady_total(0.5 * (a + b))[1]
            a += step
        raise ValueError("no resting state between -88 and -42 mV")

    def deriv(self, y, I):
        V, Ks = y[0], y[1]
        n = self.nk
        sk, sn = y[2:n], y[n:]
        ik = self.i_k(V, self.k.open(sk), Ks)
        dV = (-(ik + self.na.current(V, sn) + self.bg(V)) + I) / self.p["C"]
        return [dV, self.d_ks(ik, Ks), *self.k.deriv(V, sk), *self.na.deriv(V, sn)]

    def run(self, pulses, T, dt, kick=0.0, every=1):
        """pulses: [(on, off, amplitude)]. Each segment between pulse edges is stepped with a whole number of steps."""
        y = self.rest()
        self.nk = 2 + len(self.k.steady(y[0]))
        V0 = y[0]
        y = [y[0] + kick, *y[1:]]
        edges = sorted({0.0, T, *(e for on, off, _ in pulses for e in (on, off) if 0 < e < T)})
        ts, vs, ks = [0.0], [y[0]], [y[1]]
        for a, b in zip(edges, edges[1:]):
            mid = 0.5 * (a + b)
            I = sum(amp for on, off, amp in pulses if on <= mid < off)
            n = max(1, int(round((b - a) / dt)))
            h = (b - a) / n
            f = self.deriv
            for i in range(n):
                k1 = f(y, I)
                k2 = f([u + 0.5 * h * v for u, v in zip(y, k1)], I)
                k3 = f([u + 0.5 * h * v for u, v in zip(y, k2)], I)
                k4 = f([u + h * v for u, v in zip(y, k3)], I)
                y = [u + h / 6.0 * (p + 2 * q + 2 * r + s) for u, p, q, r, s in zip(y, k1, k2, k3, k4)]
                if not abs(y[0]) < 1e4:
                    raise ValueError("the membrane potential diverges")
                if (i + 1) % every == 0 or i == n - 1:
                    ts.append(a + (i + 1) * h)
                    vs.append(y[0])
                    ks.append(y[1])
        return V0, ts, vs, ks


def at(ts, vs, t):
    """Linear interpolation; before the pulse, the first value."""
    if t <= ts[0]:
        return vs[0]
    lo, hi = 0, len(ts) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if ts[m] <= t:
            lo = m
        else:
            hi = m
    return vs[lo] + (vs[hi] - vs[lo]) * (t - ts[lo]) / (ts[hi] - ts[lo])


def refine(ts, vs, i):
    """The vertex of the parabola through three samples around the maximum i."""
    if i in (0, len(vs) - 1) or abs((ts[i + 1] - ts[i]) - (ts[i] - ts[i - 1])) > 1e-9:
        return ts[i], vs[i]
    a, b, c = vs[i - 1], vs[i], vs[i + 1]
    den = a - 2 * b + c
    if den >= 0:
        return ts[i], b
    d = 0.5 * (a - c) / den
    return ts[i] + d * (ts[i + 1] - ts[i]), b - 0.25 * (a - c) * d


def outputs(V0, ts, vs, ks, dur, settings, acc):
    """The outputs all pulse models share."""
    pk = [refine(ts, vs, i) for i in spike_peaks(ts, vs)]
    n = int(settings["n_out"])
    i = max(range(len(vs)), key=lambda j: vs[j])
    j = min(range(i, len(vs)), key=lambda q: vs[q])
    end = [v for t, v in zip(ts, vs) if dur - 2.0 <= t <= dur] if dur >= 10.0 else []
    return {
        "V_rest": V0,
        "V_peak": refine(ts, vs, i)[1],
        "V_trough": vs[j],
        "V_steady": sum(end) / len(end) if end else None,
        "n_spikes": float(len(pk)),
        "Ks_max": max(ks) if acc else None,
        "V_t": {"x": list(settings["t_out"]), "y": [at(ts, vs, t) for t in settings["t_out"]]},
        # by ordinal, up to settings.n_out or the number fired; None for one that does not come
        "peak_times": {"x": [float(k + 1) for k in range(1, max(len(pk), n))], "y": [pk[k][0] - pk[0][0] if k < len(pk) else None for k in range(1, max(len(pk), n))]},
        "peaks": {"x": [float(k + 1) for k in range(max(len(pk), n))], "y": [pk[k][1] if k < len(pk) else None for k in range(max(len(pk), n))]},
    }


def pulse(m, inputs, settings, acc):
    V0, ts, vs, ks = m.run([(0.0, inputs["dur"], inputs["I"])], settings["T"], settings["dt"])
    return outputs(V0, ts, vs, ks, inputs["dur"], settings, acc)


def near_threshold(m, inputs, settings):
    """The response to one pulse: its peak, and 1 if it passes 0 mV. With settings.find_threshold, instead the smallest
    amplitude whose response passes 0 mV, by bisection between I_lo and I_hi to I_tol (the port I is then not used)."""
    top = lambda I: max(m.run([(0.0, inputs["dur"], I)], settings["T"], settings["dt"])[2])
    if not settings["find_threshold"]:
        v = top(inputs["I"])
        return {"V_peak": v, "n_spikes": 1.0 if v > 0 else 0.0, "I_threshold": None}
    lo, hi = settings["I_lo"], settings["I_hi"]
    if top(lo) > 0 or top(hi) <= 0:
        return {"V_peak": None, "n_spikes": None, "I_threshold": None}
    while hi - lo > settings["I_tol"]:
        mid = 0.5 * (lo + hi)
        if top(mid) > 0:
            hi = mid
        else:
            lo = mid
    return {"V_peak": None, "n_spikes": None, "I_threshold": 0.5 * (lo + hi)}


def run(inputs, settings):
    acc = settings["accumulation"]
    return pulse(Membrane(inputs, KNx(inputs), NaHH(inputs), "ghk", acc), inputs, settings, acc)
