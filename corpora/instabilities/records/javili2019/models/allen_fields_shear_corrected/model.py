# Allen's fields (Eqs. 8-11) with the shear stress taken as -d2phi/dxi deta (no factor 2). SI units.
import math


def run(inputs, settings):
    mu, lam, k, A = inputs["mu_s"], inputs["lam_s"], inputs["k"], inputs["A"]
    xi, eta = inputs["xi"], inputs["eta"]
    gamma = -(mu + lam) / (2 * mu + lam) * k  # Eq. 10
    e = math.exp(k * eta)
    s, c = math.sin(k * xi), math.cos(k * xi)
    a = (mu + lam) / (2 * mu * (2 * mu + lam))
    b = (3 * mu + lam) / (2 * mu * (2 * mu + lam))
    return {
        "u_xi": a * k**2 * eta * A * c * e,
        "u_eta": (a * k * eta - b) * k * A * s * e,
        "sigma_etaeta": -A * k**2 * (1 + gamma * eta) * s * e,
        "sigma_xieta": -A * (k**2 * (1 + gamma * eta) + k * gamma) * c * e,
    }
