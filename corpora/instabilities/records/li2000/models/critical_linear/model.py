# Linearizing Eqs. (8)-(10) about the straight state (R = 1, theta = 0, p = tau) gives
# dtheta/dxi = m - p W, dW/dxi = theta, i.e. theta'' + p theta = 0 on [0, 1/2].
# Simply supported (m = 0, W(0) = 0 so theta'(0) = 0) with theta(1/2) = 0: cos(sqrt(p)/2) = 0,
# smallest root p = pi^2. Clamped (theta(0) = 0, theta(1/2) = 0): sin(sqrt(p)/2) = 0, p = 4 pi^2.
# The slenderness lambda does not enter, as the paper says.
import math


def run(inputs, settings):
    return {"tau_cr_ss": math.pi ** 2, "tau_cr_clamped": 4.0 * math.pi ** 2}


def symbolic():
    import sympy as sp
    return {"tau_cr_ss": sp.pi ** 2, "tau_cr_clamped": 4 * sp.pi ** 2}
