# fa/f0 of Eq. 11 with keff(L) of Eqs. 5-7. Stiffnesses in pN/nm, lengths in nm.
import math


def _keff(kp, ks, kc, dc, L):
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    s = -math.expm1(-2.0 * a)
    csch = 2.0 * math.exp(-a) / s
    coth = (1.0 + math.exp(-2.0 * a)) / s
    return dc * (kp + ks) / (Lc * (a + 2.0 * csch + (kp / ks + ks / kp) * coth))


def run(inputs, settings):
    k = _keff(inputs["kp"], inputs["ks"], inputs["kc"], inputs["dc"], inputs["Ln"] * inputs["dc"])
    ka, kN, beta = inputs["ka"], inputs["kN"], inputs["beta"]
    return {"fa_over_f0": 1.0 / (1.0 - beta + ka / k + ka / kN)}
