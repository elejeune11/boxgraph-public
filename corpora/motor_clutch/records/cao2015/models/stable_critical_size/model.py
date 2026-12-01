# J/D = fa dc - 2 Delta mu0 (Eqs. 12-14), fa from Eq. 11 with keff(L) of Eqs. 5-7.
# keff rises from 0, peaks once, and falls back to 0, so J = 0 has at most two roots:
# Lnu on the rising branch and Lst on the falling branch. No growth anywhere (the peak
# of fa dc below 2 Delta mu0): both are None.
# Units: pN, pN/nm, nm; kBT = 1.380649e-2 pN nm/K x T.
import math

from scipy.optimize import brentq

KB = 1.380649e-2  # pN nm / K


def _keff(kp, ks, kc, dc, L):
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    s = -math.expm1(-2.0 * a)
    csch = 2.0 * math.exp(-a) / s
    coth = (1.0 + math.exp(-2.0 * a)) / s
    return dc * (kp + ks) / (Lc * (a + 2.0 * csch + (kp / ks + ks / kp) * coth))


def run(inputs, settings):
    kp, ks, kc, dc = inputs["kp"], inputs["ks"], inputs["kc"], inputs["dc"]
    f0, ka, beta, kN = inputs["f0"], inputs["ka"], inputs["beta"], inputs["kN"]
    barrier = 2.0 * inputs["dmu0"] * KB * inputs["T"]
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))

    def g(L):
        return f0 / (1.0 - beta + ka / _keff(kp, ks, kc, dc, L) + ka / kN) * dc - barrier

    n = int(settings.get("n_grid", 4000))
    lo, hi = math.log(1e-3 * Lc), math.log(1e5 * Lc)
    grid = [math.exp(lo + (hi - lo) * i / (n - 1)) for i in range(n)]
    vals = [g(L) for L in grid]
    i = max(range(n), key=lambda j: vals[j])
    if vals[i] <= 0:
        return {"Lst": None, "Lnu": None}
    Lnu = brentq(g, grid[0], grid[i], xtol=1e-9, rtol=1e-12)
    Lst = brentq(g, grid[i], grid[-1], xtol=1e-9, rtol=1e-12)
    return {"Lst": Lst, "Lnu": Lnu}
