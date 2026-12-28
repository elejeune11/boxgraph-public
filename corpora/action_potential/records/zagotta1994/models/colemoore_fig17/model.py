# Kinetic scheme of Fig. 17 (Fig. 7 when eta = 0): four subunits R1 <-> R2 <-> A, the all-A state is
# O (its first closing 4 delta/theta), O <-> Cf. Each rate of a subunit is multiplied by the
# electrostatic factors of the transitions already made by the OTHER subunits, as labelled in Fig. 17:
# x_k^(others past the first transition) * y_k^(others in A), with (Eqs. A7-A14)
# x_a = exp(-za zx eta/VT), x_b = exp(zb zx eta/VT), x_g = exp(-zg zx eta/VT), x_d = exp(zd zx eta/VT),
# y_k the same with zy; zx = za + zb (A5), zy = zg + zd (A6). Rates (A1-A4): k = k0 exp(+-z V/VT).
# Relative Cole-Moore delay (Fig. 16): from equilibrium at the holding voltage, a step to the test
# voltage; the time at which P(O) reaches half its final value, divided by the same time after holding
# at the reference voltage.
import math

import numpy as np


def _states():
    st = [(n1, n2, 4 - n1 - n2) for n1 in range(4, -1, -1) for n2 in range(4 - n1, -1, -1)]
    st = [s for s in st if s != (0, 0, 4)]
    return st + ["O", "Cf"]


STATES = _states()
IDX = {s: i for i, s in enumerate(STATES)}


def qmatrix(p, V, eta=0.0):
    VT = p["VT"]
    za, zb, zg, zd = p["za"], p["zb"], p["zg"], p["zd"]
    a = p["alpha0"] * math.exp(za * V / VT)
    b = p["beta0"] * math.exp(-zb * V / VT)
    g = p["gamma0"] * math.exp(zg * V / VT)
    d = p["delta0"] * math.exp(-zd * V / VT)
    zx, zy = za + zb, zg + zd
    xa, xb = math.exp(-za * zx * eta / VT), math.exp(zb * zx * eta / VT)
    xg, xd = math.exp(-zg * zx * eta / VT), math.exp(zd * zx * eta / VT)
    ya, yb = math.exp(-za * zy * eta / VT), math.exp(zb * zy * eta / VT)
    yg, yd = math.exp(-zg * zy * eta / VT), math.exp(zd * zy * eta / VT)
    n = len(STATES)
    Q = np.zeros((n, n))

    def key(s):
        return "O" if s == (0, 0, 4) else s

    def add(src, dst, k):
        Q[IDX[dst], IDX[key(src)]] += k

    for s in STATES[:-2] + [(0, 0, 4)]:
        n1, n2, nA = s
        if n1:  # R1 -> R2; others past first: n2 + nA, others in A: nA
            add(s, key((n1 - 1, n2 + 1, nA)), n1 * a * xa ** (n2 + nA) * ya ** nA)
        if n2:  # R2 -> R1
            add(s, key((n1 + 1, n2 - 1, nA)), n2 * b * xb ** (n2 - 1 + nA) * yb ** nA)
            # R2 -> A
            add(s, key((n1, n2 - 1, nA + 1)), n2 * g * xg ** (n2 - 1 + nA) * yg ** nA)
        if nA:  # A -> R2, slowed by theta out of O
            k = nA * d * xd ** (n2 + nA - 1) * yd ** (nA - 1)
            if s == (0, 0, 4):
                k /= p["theta"]
            add(s, key((n1, n2 + 1, nA - 1)), k)
    Q[IDX["Cf"], IDX["O"]] += p["kOCf"]
    Q[IDX["O"], IDX["Cf"]] += p["kCfO0"] * math.exp(p["zCfO"] * V / VT)
    Q -= np.diag(Q.sum(axis=0))
    return Q  # dp/dt = Q p


def equilibrium(Q):
    w, v = np.linalg.eig(Q)
    i = int(np.argmin(np.abs(w)))
    x = np.real(v[:, i])
    return x / x.sum()


class Propagator:
    def __init__(self, Q, p0):
        w, v = np.linalg.eig(Q)
        self.w = np.real(w)
        self.v = np.real(v)
        self.c = np.linalg.solve(self.v, p0)

    def p(self, t):
        return self.v @ (self.c * np.exp(self.w * t))


def po_course(p, V_hold, V, eta=0.0):
    """P(O)(t) after a step from equilibrium at V_hold to V, and its final value"""
    p0 = equilibrium(qmatrix(p, V_hold, eta))
    Q = qmatrix(p, V, eta)
    pr = Propagator(Q, p0)
    final = equilibrium(Q)[IDX["O"]]
    return (lambda t: pr.p(t)[IDX["O"]]), final


def t_half(p, V_hold, V, eta, steps):
    f, final = po_course(p, V_hold, V, eta)
    target = 0.5 * final
    if f(0.0) >= target:
        return 0.0
    lo, hi = 0.0, 1e-4
    while f(hi) < target:
        lo, hi = hi, hi * 2
    for _ in range(int(steps)):   # bisection steps, a numerical setting
        mid = 0.5 * (lo + hi)
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def relative_delay(p, eta, steps):
    return t_half(p, p["V"], p["V_test"], eta, steps) / t_half(p, p["V_ref"], p["V_test"], eta, steps)


def run(inputs, settings):
    return {"D": relative_delay(inputs, inputs["eta"], settings["bisection_steps"])}
