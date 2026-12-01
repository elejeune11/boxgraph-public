"""Eq. 14, the large-eps- (fast unbinding, low speed) limit of Eqs. 12-13:
f = k+/(k- + k+) kappa <v>/k-,  p(q=0) = k-/(k- + k+)."""


def run(inputs, settings):
    kp, km = inputs["kplus"], inputs["kminus"]
    f = kp / (km + kp) * inputs["kappa"] * inputs["v"] / km      # pN/nm * nm/s / (1/s) = pN
    return {"f": f, "F": inputs["N"] * f, "p0": km / (km + kp)}


def symbolic():
    import sympy as sp
    v, kplus, kminus, kappa, N = sp.symbols("v kplus kminus kappa N", positive=True)
    f = kplus / (kminus + kplus) * kappa * v / kminus
    return {"f": f, "F": N * f, "p0": kminus / (kminus + kplus)}
