# Helper for the relation to biot1963: Biot's critical state of an incompressible neo-Hookean
# half-space in plane strain, written as the nominal strain shen2024 uses (eps = g/(1+g)).
# Under constrained in-plane growth g, the elastic in-plane stretch is lambda = 1/(1 + g),
# so eps = g/(1 + g) = 1 - lambda.


def _root():
    # positive real root of zeta^3 + 2 zeta^2 - 2 = 0 (Biot Eq. 2.9), by bisection on [0, 1]
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid**3 + 2 * mid**2 - 2 > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def run(inputs, settings):
    zeta = _root()
    lam = ((1 - zeta) / (1 + zeta)) ** 0.25  # Biot Eq. 4.2 solved for lambda
    return {"zeta": zeta, "lam": lam, "eps_s": 1 - lam}
