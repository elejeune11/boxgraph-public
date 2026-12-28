# The Vandenberg and Bezanilla (1991b) sodium current as Clay (2005) gives it in Appendix A (p. 86), and its peak in a
# voltage step. Every model of this record that uses this sodium current takes it from here.
#   I_Na = gNa' pO V [exp((V - E_Na)/kTq) - 1] / {[exp(V/kTq) - 1] [1 + 0.4 exp(-0.38 V/kTq)]}              (A.1, Eq. 8)
#   dpC2/dt = y - (2y + z) pC2 + (z - y) pC3 - y (pC4 + pC5 + pI + pI4 + pI5)                                (A.2)
#   dpC3/dt = y pC2 - (y + z) pC2 + z pC4                                                                    (A.3)
#   dpC4/dt = y pC3 - (a + z + g) pC4 + b pC5 + j pI4                                                        (A.4)
#   dpC5/dt = a pC4 - (b + c) pC5 + d pO                                                                     (A.5)
#   dpI/dt  = -(d + i) pI + c pI5 + f pO                                                                     (A.6)
#   dpI4/dt = g pC4 - (j + a) pI4 + b pI5                                                                    (A.7)
#   dpI5/dt = d pI + a pI4 - (b + c) pI5                                                                     (A.8)
#   dpO/dt  = c pC5 + i pI - (d + f) pO                                                                      (A.9)
# Rates: r(V) = A_r exp(s_r (V - V10)); g and i are not printed (added inputs).
# printed = True keeps A.2 and A.3 as printed; printed = False uses what the diagram of p. 71 gives:
# pO inside the bracket of A.2 (pC1 = 1 - all the others), and -(y + z) pC3 in A.3.
import importlib.util
import math
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)

NAMES = "abcdfgijyz"


def solve(A, b):
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    A = [row[:] + [v] for row, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[p][i]) < 1e-300:
            raise ValueError("the steady state is not unique")
        A[i], A[p] = A[p], A[i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f:
                for c in range(i, n + 1):
                    A[r][c] -= f * A[i][c]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (A[i][n] - sum(A[i][c] * x[c] for c in range(i + 1, n))) / A[i][i]
    return x


class NaVB:
    """State [C2, C3, C4, C5, I, I4, I5, O]."""

    def __init__(self, p, printed):
        self.p, self.printed = p, printed
        self.g, self.E, self.k = p["gNa"], p["ENa"], p["kTq"]
        self.r = [(p["A_" + n], p["s_" + n]) for n in NAMES]

    def rates(self, V):
        u = V - self.p["V10"]
        return [A * math.exp(s * u) for A, s in self.r]

    def deriv(self, V, q):
        a, b, c, d, f, g, i, j, y, z = self.rates(V)
        C2, C3, C4, C5, I, I4, I5, O = q
        rest = C4 + C5 + I + I4 + I5
        if self.printed:
            d2 = y - (2 * y + z) * C2 + (z - y) * C3 - y * rest
            d3 = y * C2 - (y + z) * C2 + z * C4
        else:
            d2 = y - (2 * y + z) * C2 + (z - y) * C3 - y * (rest + O)
            d3 = y * C2 - (y + z) * C3 + z * C4
        return [d2, d3, y * C3 - (a + z + g) * C4 + b * C5 + j * I4, a * C4 - (b + c) * C5 + d * O,
                -(d + i) * I + c * I5 + f * O, g * C4 - (j + a) * I4 + b * I5, d * I + a * I4 - (b + c) * I5,
                c * C5 + i * I - (d + f) * O]

    def steady(self, V):
        const = self.deriv(V, [0.0] * 8)
        cols = []
        for k in range(8):
            e = [0.0] * 8
            e[k] = 1.0
            cols.append([v - w for v, w in zip(self.deriv(V, e), const)])
        return solve([[cols[c][r] for c in range(8)] for r in range(8)], [-v for v in const])

    def current(self, V, q):
        # ghk carries the V -> 0 limit
        return self.g * q[7] * M.ghk(V, self.E, self.k) / (1.0 + self.p["bCa"] * math.exp(-self.p["dCa"] * V / self.k))


def peak(inputs, settings, printed):
    na = NaVB(inputs, printed)
    V, dt = inputs["V"], settings["dt"]
    q = na.steady(inputs["Vh"])
    best = 0.0
    for _ in range(int(round(settings["T"] / dt))):
        k1 = na.deriv(V, q)
        k2 = na.deriv(V, [u + 0.5 * dt * v for u, v in zip(q, k1)])
        k3 = na.deriv(V, [u + 0.5 * dt * v for u, v in zip(q, k2)])
        k4 = na.deriv(V, [u + dt * v for u, v in zip(q, k3)])
        q = [u + dt / 6 * (w + 2 * x + 2 * y + z) for u, w, x, y, z in zip(q, k1, k2, k3, k4)]
        if not abs(q[7]) < 1e3:            # not a probability any more: the equations as given have no bounded solution here
            return {"Ipeak": None}
        best = min(best, na.current(V, q))
    return {"Ipeak": -best * 1e-3}          # uA to mA/cm^2; the paper prints the inward amplitude without a sign


def run(inputs, settings):
    return peak(inputs, settings, True)
