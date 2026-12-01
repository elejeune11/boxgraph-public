"""SLS (spring mu2 in series with a Kelvin element mu1, eta1, Eq. 2) in series with the Bingham plastic
element (Eq. 4). The stress is piecewise constant (sigma for t_c, then 0), so each element's strain is
integrated exactly: the spring follows sigma, the Kelvin strain relaxes with time eta1/mu1, and the
plastic strain grows at the constant rate of Eq. 4 during creep and stops at sigma = 0. The recovery
runs until equilibrium (the paper: 'the strain was monitored until it reached equilibrium'), when the
elastic and viscoelastic strains are fully recovered and only the plastic strain remains."""
import math


def _rate(sig, sy, eta):
    if abs(sig) <= sy:
        return 0.0
    return (1.0 / eta) * (1.0 - sy / abs(sig)) * sig


def _degree(sig, mu1, mu2, eta1, eta, sy, tc):
    eps_p = _rate(sig, sy, eta) * tc
    eps_max = sig / mu2 + (sig / mu1) * (1.0 - math.exp(-mu1 * tc / eta1)) + eps_p
    return eps_p / eps_max          # eps_irreversible = eps_p after full recovery


def run(inputs, settings):
    a = (inputs["mu1"], inputs["mu2"], inputs["eta1"], inputs["eta"], inputs["sigma_y"], inputs["t_c"])
    d = _degree(inputs["sigma"], *a)
    d_ref = _degree(inputs["sigma_ref"], *a)
    return {"D": d, "D_norm": d / d_ref}
