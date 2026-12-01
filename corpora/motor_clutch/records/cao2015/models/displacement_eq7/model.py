# Eq. 7 as printed (p. 3), with Lc from Eq. 5. Forces in pN, stiffnesses in pN/nm, lengths in nm.
import math


def run(inputs, settings):
    fa, kp, ks, kc, dc, L = (inputs[k] for k in ("fa", "kp", "ks", "kc", "dc", "L"))
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    e2 = math.exp(-2.0 * a)
    s = -math.expm1(-2.0 * a)
    csch = 2.0 * math.exp(-a) / s
    coth = (1.0 + e2) / s
    return {"uFA": fa * Lc / (dc * (kp + ks)) * (a + 2.0 * csch + (kp / ks + ks / kp) * coth)}


def symbolic():
    import sympy as sp
    fa, kp, ks, kc, dc, L = sp.symbols("fa kp ks kc dc L", positive=True)
    Lc = dc * sp.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    return {"uFA": fa * Lc / (dc * (kp + ks)) * (a + 2 / sp.sinh(a) + (kp / ks + ks / kp) * sp.cosh(a) / sp.sinh(a))}
