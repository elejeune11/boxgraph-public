# Classical stability of a vertical cantilever (clamped base, free top) loaded by a uniform
# axial load q per unit length (Timoshenko & Gere, Sec. 2.13, cited as [34]).
# With z measured from the free end, the shear balance B w''' + q z w' = 0 has the solution
# w' ~ sqrt(z) J_{-1/3}((2/3) sqrt(q/B) z^(3/2)); the clamped base w'(L) = 0 gives
# (2/3) sqrt(q L^3 / B) = j, the first zero of J_{-1/3}. With q = zeta_par U and
# l^3 = B / (zeta_par U) (Eq. 1), Lcr / l = (3 j / 2)^(2/3).
from scipy.optimize import brentq
from scipy.special import jv


def run(inputs, settings):
    j = brentq(lambda x: jv(-1.0 / 3.0, x), 1.0, 2.5)
    return {"Lcr_ratio": (1.5 * j) ** (2.0 / 3.0)}
