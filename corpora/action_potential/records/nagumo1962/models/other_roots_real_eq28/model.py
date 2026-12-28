# The beta below which the two other roots of the characteristic equation (28),
#   H(lambda) = beta lambda^3 - lambda^2 - mu lambda - 1 = 0,
# are real, found from Eq. 28 itself: the paper says that for mu > 2 and beta < beta0(mu) they are
# real negative, and complex conjugate otherwise. H always has one real positive root; the boundary
# is found by bisection on beta (on a logarithmic scale) between a beta where all three roots are
# real and one where two are complex. Returns None where no beta in the bracket has three real roots.
import numpy as np


def _all_real(beta, mu, tol):
    roots = np.roots([beta, -1.0, -mu, -1.0])
    return all(abs(r.imag) <= tol * max(1.0, abs(r)) for r in roots)


def run(inputs, settings):
    mu = float(inputs["mu"])
    lo, hi, tol = float(settings["beta_lo"]), float(settings["beta_hi"]), float(settings["imag_tol"])
    if not _all_real(lo, mu, tol) or _all_real(hi, mu, tol):
        return {"beta0": None}
    for _ in range(int(settings["n_bisect"])):
        mid = (lo * hi) ** 0.5
        if _all_real(mid, mu, tol):
            lo = mid
        else:
            hi = mid
    return {"beta0": (lo * hi) ** 0.5}
