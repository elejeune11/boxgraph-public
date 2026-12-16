# Rayleigh-Ritz with axial displacement for a pinned-pinned column with immovable ends (Eqs. 1-4).
# Units: L = 1, r = 1, EI = 1, so EA = EI/r^2 = 1 and lambda = Pt L^2/(EI) = Pt.
# eps_x = du/dx + (dw/dx)^2/2 (the "axial strain including nonlinear terms"); psi_x = d2w/dx2.
# beta1 = a (central deflection) is fixed at a/r. beta2 minimises U (U is quadratic in it),
# and stationarity in beta1 gives Pt. gamma then follows from Eq. 21.
import math

from scipy.integrate import quad

Q = dict(epsabs=1e-14, epsrel=1e-13, limit=200)


def run(inputs, settings):
    b1 = float(inputs["a_over_r"])
    dphi = lambda x: math.pi * math.cos(math.pi * x)              # d/dx sin(pi x)
    ddphi = lambda x: -math.pi ** 2 * math.sin(math.pi * x)
    dpsi = lambda x: 2 * math.pi * math.cos(2 * math.pi * x)      # d/dx sin(2 pi x)
    # dU/dbeta2 = 0  ->  beta2 = -(beta1^2/2) int phi'^2 psi' / int psi'^2
    b2 = -0.5 * b1 ** 2 * quad(lambda x: dphi(x) ** 2 * dpsi(x), 0, 1, **Q)[0] / quad(lambda x: dpsi(x) ** 2, 0, 1, **Q)[0]
    eps = lambda x: b2 * dpsi(x) + 0.5 * (b1 * dphi(x)) ** 2
    dU_db1 = quad(lambda x: eps(x) * b1 * dphi(x) ** 2, 0, 1, **Q)[0] + b1 * quad(lambda x: ddphi(x) ** 2, 0, 1, **Q)[0]
    dG_db1 = b1 * quad(lambda x: dphi(x) ** 2, 0, 1, **Q)[0]       # d/dbeta1 of (1/2) int w'^2
    lam_NL = dU_db1 / dG_db1
    lam_L = quad(lambda x: ddphi(x) ** 2, 0, 1, **Q)[0] / quad(lambda x: dphi(x) ** 2, 0, 1, **Q)[0]  # a -> 0
    return {"gamma": (lam_NL / lam_L - 1.0) / b1 ** 2}
