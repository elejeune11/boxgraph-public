# The 16-state linear sequential model of the Appendix: C1 <-> C2 <-> ... <-> C15 <-> O, with the
# Eyring rates of Eqs. A1a and A1b,
#   alpha_i(V) = (kT/h) exp(-WA_i + z_i e V / 2kT),  beta_i(V) = (kT/h) exp(-WB_i - z_i e V / 2kT),
# and one parameter row of Table AI each for transition 1, transitions 2 to n-3, n-2 and n-1.
# This file also holds the scheme's functions that the other models of the record load.
# Units here: V in mV, T in K, rates in 1/ms, charge in electronic charges.
import math

import numpy as np

K_B = 1.380649e-23       # J/K
H = 6.62607015e-34       # J s
E = 1.602176634e-19      # C


def params(inputs):
    """z_i, WA_i, WB_i of the n - 1 transitions, from the four rows of Table AI"""
    n_mid = int(round(inputs["n"])) - 4   # transitions 2 to n - 3
    def col(k):
        return np.array([inputs[k + "1"]] + [inputs[k + "m"]] * n_mid + [inputs[k + "p"], inputs[k + "l"]], float)
    return col("z"), col("WA"), col("WB")


def rates(P, V, T):
    z, WA, WB = P
    k0 = K_B * T / H * 1e-3                       # 1/ms
    u = z * E * V * 1e-3 / (2 * K_B * T)
    return k0 * np.exp(-WA + u), k0 * np.exp(-WB - u)


def equilibrium(P, V, T):
    """occupancies of C1 ... O at steady state"""
    a, b = rates(P, V, T)
    logw = np.concatenate([[0.0], np.cumsum(np.log(a) - np.log(b))])
    w = np.exp(logw - logw.max())
    return w / w.sum()


def charge_moved(P, p):
    """charge (e) moved per channel to reach the occupancies p from the state C1"""
    return float(np.dot(np.concatenate([[0.0], np.cumsum(P[0])]), p))


class Step:
    """Relaxation of the occupancies after a step to V, by the eigenvalues and eigenvectors of the
    rate matrix (made symmetric with the steady-state occupancies, so that they are real)."""

    def __init__(self, P, V, T, p0):
        a, b = rates(P, V, T)
        n = len(a) + 1
        self.z, self.a, self.b = P[0], a, b
        self.pinf = equilibrium(P, V, T)
        S = np.zeros((n, n))
        i = np.arange(n - 1)
        S[i, i] -= a
        S[i + 1, i + 1] -= b
        S[i, i + 1] = S[i + 1, i] = np.sqrt(a * b)
        self.w, U = np.linalg.eigh(S)             # ascending: the last one is the zero eigenvalue
        self.w[-1] = 0.0
        r = np.sqrt(self.pinf)
        self.M = r[:, None] * U
        self.c = U.T @ (np.asarray(p0) / r)

    def p(self, t):
        """occupancies at time t (ms); a row per time for an array"""
        t = np.atleast_1d(np.asarray(t, float))
        return (np.exp(np.outer(t, self.w)) * self.c) @ self.M.T

    def open(self, t):
        return self.p(t)[:, -1]

    def gating_current(self, t):
        """charge moved per unit time, e/ms per channel"""
        p = self.p(t)
        return (p[:, :-1] * self.a - p[:, 1:] * self.b) @ self.z


def run(inputs, settings):
    P = params(inputs)
    p = equilibrium(P, inputs["V"], inputs["T"])
    return {"fo": float(p[-1]), "Qrel": charge_moved(P, p) / float(P[0].sum())}


def symbolic():
    import sympy as sp
    names = [k + s for k in ("z", "WA", "WB") for s in ("1", "m", "p", "l")]
    s = {k: sp.Symbol(k, positive=True) for k in names}
    V, T, n = sp.Symbol("V", real=True), sp.Symbol("T", positive=True), sp.Symbol("n", positive=True)
    u = sp.Float(E * 1e-3 / K_B) * V / T
    row = lambda r: (s["z" + r], sp.exp(s["WB" + r] - s["WA" + r] + s["z" + r] * u))  # noqa: E731
    seq = [row("1")] + [row("m")] * 12 + [row("p"), row("l")]     # n = 16, the paper's number of states
    w, q, W, Q = sp.Integer(1), sp.Integer(0), sp.Integer(1), sp.Integer(0)
    for z, K in seq:
        w, q = w * K, q + z
        W, Q = W + w, Q + q * w
    return {"fo": w / W, "Qrel": Q / (q * W)}
