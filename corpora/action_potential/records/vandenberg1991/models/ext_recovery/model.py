# Extended 9-state model of Table 3, run as in the Fig. 11 legend:
# from equilibrium at the holding potential, a pulse (10 ms to +10 mV) inactivates the channels;
# then at the recovery potential V the total inactivated probability Itot = I4 + I5 + I declines,
# and its time constant is fitted as a single exponential.
# Rates in 1/s, V in mV, times in ms at the ports. The state equations are linear with constant
# coefficients during each step, so they are solved exactly with a matrix exponential
# (the paper integrated them by the Euler method).
import numpy as np
from scipy.linalg import expm

RATES = ["y", "z", "a", "b", "c", "d", "f", "i", "g"]
# sign of the exponent as printed in Table 3: + for y, a, c, f, g; - for z, b, d, i
SIGN = {"y": 1, "z": -1, "a": 1, "b": -1, "c": 1, "d": -1, "f": 1, "i": -1, "g": 1}
# state order: C1 C2 C3 C4 C5 O I4 I5 I
STATES = ["C1", "C2", "C3", "C4", "C5", "O", "I4", "I5", "I"]


def rates(inp, V):
    k = {}
    for r in RATES:
        k[r] = inp["A_" + r] * np.exp(SIGN[r] * inp["q_" + r] * inp["x_" + r] * V / inp["RT_F"])
    k["j"] = k["g"] * k["i"] / k["f"]
    return k


def generator(inp, V):
    k = rates(inp, V)
    s = {n: idx for idx, n in enumerate(STATES)}
    Q = np.zeros((9, 9))
    for a_, b_, r in [("C1", "C2", "y"), ("C2", "C1", "z"), ("C2", "C3", "y"), ("C3", "C2", "z"),
                      ("C3", "C4", "y"), ("C4", "C3", "z"), ("C4", "C5", "a"), ("C5", "C4", "b"),
                      ("C5", "O", "c"), ("O", "C5", "d"), ("I4", "I5", "a"), ("I5", "I4", "b"),
                      ("I5", "I", "c"), ("I", "I5", "d"), ("C4", "I4", "g"), ("I4", "C4", "j"),
                      ("O", "I", "f"), ("I", "O", "i")]:
        Q[s[a_], s[b_]] += k[r]
    np.fill_diagonal(Q, -Q.sum(axis=1))
    return Q


def equilibrium(inp, V):
    Q = generator(inp, V)
    A = np.vstack([Q.T, np.ones(9)])
    rhs = np.zeros(10)
    rhs[-1] = 1.0
    return np.linalg.lstsq(A, rhs, rcond=None)[0]


def run(inputs, settings):
    p0 = equilibrium(inputs, inputs["V_hold"])
    p1 = p0 @ expm(generator(inputs, inputs["V_pulse"]) * inputs["t_pulse"] * 1e-3)
    frac = float(p1[6:].sum())
    V = inputs["V"]
    Q = generator(inputs, V)
    pinf = equilibrium(inputs, V)[6:].sum()
    dt = settings["dt"] * 1e-3
    step = expm(Q * dt)
    p = p1.copy()
    I0 = p[6:].sum()
    ts, ys = [0.0], [1.0]
    t = 0.0
    while ys[-1] > settings["y_lo"] and t < settings["t_max"] * 1e-3:
        p = p @ step
        t += dt
        ts.append(t)
        ys.append((p[6:].sum() - pinf) / (I0 - pinf))
    ts, ys = np.array(ts), np.array(ys)
    sel = (ys <= settings["y_hi"]) & (ys >= settings["y_lo"])
    slope = np.polyfit(ts[sel], np.log(ys[sel]), 1)[0]
    return {"tau": -1e3 / slope, "frac_inact": frac}
