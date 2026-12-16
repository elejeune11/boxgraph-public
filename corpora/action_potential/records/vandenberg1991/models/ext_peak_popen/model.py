# Extended 9-state model of Table 3: peak probability of being open during a step from
# equilibrium at the holding potential to V (the "peak F-V curve" of p. 19).
# Rates in 1/s, V in mV. The step response is computed exactly with a matrix exponential
# on a time grid of `dt` ms up to `t_max` ms.
import numpy as np
from scipy.linalg import expm

RATES = ["y", "z", "a", "b", "c", "d", "f", "i", "g"]
SIGN = {"y": 1, "z": -1, "a": 1, "b": -1, "c": 1, "d": -1, "f": 1, "i": -1, "g": 1}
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
    p = equilibrium(inputs, inputs["V_hold"])
    step = expm(generator(inputs, inputs["V"]) * settings["dt"] * 1e-3)
    n = int(round(settings["t_max"] / settings["dt"]))
    best = p[5]
    for _ in range(n):
        p = p @ step
        best = max(best, p[5])
    return {"P_peak": float(best)}
