# The stable size depends on f0, ka, beta, kN and Delta mu0 only through one threshold keff*
# (J = 0 <=> keff = keff*). keff* is taken from a reference stable size; the stable size at
# another ks is the root of keff(L; ks) = keff* beyond the peak of keff. None if keff* is above
# the peak (no growth). Units: pN/nm, nm.
import math

from scipy.optimize import brentq


def _keff(kp, ks, kc, dc, L):
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    s = -math.expm1(-2.0 * a)
    csch = 2.0 * math.exp(-a) / s
    coth = (1.0 + math.exp(-2.0 * a)) / s
    return dc * (kp + ks) / (Lc * (a + 2.0 * csch + (kp / ks + ks / kp) * coth))


def run(inputs, settings):
    kp, kc, dc, ks = inputs["kp"], inputs["kc"], inputs["dc"], inputs["ks"]
    target = _keff(kp, inputs["ks_ref"], kc, dc, inputs["L_ref"])
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    n = int(settings.get("n_grid", 4000))
    lo, hi = math.log(1e-3 * Lc), math.log(1e5 * Lc)
    grid = [math.exp(lo + (hi - lo) * i / (n - 1)) for i in range(n)]
    vals = [_keff(kp, ks, kc, dc, L) for L in grid]
    i = max(range(n), key=lambda j: vals[j])
    if vals[i] <= target:
        return {"Lst": None}
    Lst = brentq(lambda L: _keff(kp, ks, kc, dc, L) - target, grid[i], grid[-1], xtol=1e-9, rtol=1e-12)
    return {"Lst": Lst}
