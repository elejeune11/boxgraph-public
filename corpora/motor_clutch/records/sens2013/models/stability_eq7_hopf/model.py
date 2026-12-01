"""Eq. 7 written in units where time is 1/k_off^0, force is N f* and velocity is v_beta.

With phi = F/(N f*), kappa = K/(N k_b) and v_beta = k_off^0 f*/k_b (Eq. 3), Eq. 7 reads
  dphi/dtau = kappa (v0t - vt(phi, n)),   dn/dtau = r_on - (r_on + r(phi, n)) n,
where F = N f* n (v/v_beta)/r and v = v_beta r log r give phi = n log r. The trace of the
Jacobian is linear in kappa; the Hopf point is where it vanishes. Derivatives are taken by
central differences of the right-hand side itself, not from a hand-derived Jacobian.
"""
import math

from scipy.optimize import brentq
from scipy.special import lambertw


def _rhs(phi, n, kappa, v0t, ron):
    r = math.exp(phi / n)
    vt = r * math.log(r)
    return kappa * (v0t - vt), ron - (ron + r) * n


def run(inputs, settings):
    v0t, ron = inputs["v0t"], inputs["ron"]
    h = settings.get("h", 1e-6)
    # stationary point: v = v0, n from dn/dt = 0, phi = n log r0
    L0 = float(lambertw(v0t).real)
    r0 = math.exp(L0)
    # n0 by root finding on dn/dt = 0 along phi = n log r0 (r stays r0 there)
    n0 = brentq(lambda n: _rhs(n * L0, n, 0.0, v0t, ron)[1], 1e-15, 1.0, xtol=1e-15)
    phi0 = n0 * L0

    def trace(kappa):
        dp = (_rhs(phi0 + h * phi0, n0, kappa, v0t, ron)[0] - _rhs(phi0 - h * phi0, n0, kappa, v0t, ron)[0]) / (2 * h * phi0)
        dn = (_rhs(phi0, n0 + h * n0, kappa, v0t, ron)[1] - _rhs(phi0, n0 - h * n0, kappa, v0t, ron)[1]) / (2 * h * n0)
        return dp + dn

    t0, t1 = trace(0.0), trace(1.0)  # trace = t0 + kappa (t1 - t0)
    return {"kc": -t0 / (t1 - t0)}
