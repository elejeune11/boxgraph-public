# Intuitive method for a pinned-clamped column (Eqs. 5, 7, 16-20).
# Rayleigh-Ritz on Eq. 16 without the axial energy: bending (EI/2) int w''^2 against
# work (Pt/2) int w'^2 gives K a = lambda G a in xi = x/L. The lowest eigenvalue is lambda_L
# (Eq. 18). Its eigenvector, scaled to unit central displacement (deflection in units of r,
# so a/r = 1), gives lambda_Ta = (1/2) int (dw/dxi)^2 dxi (Eq. 5 -> Eq. 19).
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.linalg import eigh

PHI = [np.array([0.0, 0.5, 0.0, -1.5, 1.0]),        # xi/2 - 3 xi^3/2 + xi^4
       np.array([0.0, 1.0, 0.0, -2.0, 0.0, 1.0])]   # xi - 2 xi^3 + xi^5


def _int01(c):
    ci = P.polyint(c)
    return P.polyval(1.0, ci) - P.polyval(0.0, ci)


def run(inputs, settings):
    d1 = [P.polyder(p, 1) for p in PHI]
    d2 = [P.polyder(p, 2) for p in PHI]
    K = np.array([[_int01(P.polymul(d2[i], d2[j])) for j in range(2)] for i in range(2)])
    G = np.array([[_int01(P.polymul(d1[i], d1[j])) for j in range(2)] for i in range(2)])
    vals, vecs = eigh(K, G)
    lam_L = float(vals[0])
    v = vecs[:, 0]
    xc = float(settings.get("xi_centre", 0.5))
    v = v / sum(v[k] * P.polyval(xc, PHI[k]) for k in range(2))
    c_Ta = 0.5 * float(v @ G @ v)
    return {"lambda_L": lam_L, "lambda_Ta": c_Ta, "gamma": c_Ta / lam_L}
