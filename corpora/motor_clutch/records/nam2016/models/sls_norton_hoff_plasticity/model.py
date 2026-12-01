"""SLS (Eq. 2) in series with the Norton-Hoff plastic element as printed (Eq. 5). As in
sls_bingham_plasticity, the stress is piecewise constant and each element's strain is integrated
exactly; the recovery runs to equilibrium, leaving only the plastic strain. Eq. 5 as printed,
(1 - sigma_y/|sigma|)(sigma/eta)^N, is evaluated with sigma in Pa and eta in Pa*s, its value taken
as a strain rate in 1/s."""
import math


def _rate(sig, sy, eta, n):
    if abs(sig) <= sy:
        return 0.0
    return (1.0 - sy / abs(sig)) * math.copysign(abs(sig / eta) ** n, sig)


def _degree(sig, mu1, mu2, eta1, eta, n, sy, tc):
    eps_p = _rate(sig, sy, eta, n) * tc
    eps_max = sig / mu2 + (sig / mu1) * (1.0 - math.exp(-mu1 * tc / eta1)) + eps_p
    return eps_p / eps_max


def run(inputs, settings):
    a = (inputs["mu1"], inputs["mu2"], inputs["eta1"], inputs["eta"], inputs["N"], inputs["sigma_y"], inputs["t_c"])
    d = _degree(inputs["sigma"], *a)
    d_ref = _degree(inputs["sigma_ref"], *a)
    return {"D": d, "D_norm": d / d_ref}
