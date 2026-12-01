# keff = fa/uFA (Eq. 6) with uFA of Eq. 7: fa cancels. Stiffnesses in pN/nm, lengths in nm.
import math


def keff(kp, ks, kc, dc, L):
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    s = -math.expm1(-2.0 * a)
    csch = 2.0 * math.exp(-a) / s
    coth = (1.0 + math.exp(-2.0 * a)) / s
    return dc * (kp + ks) / (Lc * (a + 2.0 * csch + (kp / ks + ks / kp) * coth))


def run(inputs, settings):
    return {"keff": keff(inputs["kp"], inputs["ks"], inputs["kc"], inputs["dc"], inputs["L"])}


def symbolic():
    import sympy as sp
    kp, ks, kc, dc, L = sp.symbols("kp ks kc dc L", positive=True)
    Lc = dc * sp.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    return {"keff": dc * (kp + ks) / (Lc * (a + 2 / sp.sinh(a) + (kp / ks + ks / kp) * sp.cosh(a) / sp.sinh(a)))}
