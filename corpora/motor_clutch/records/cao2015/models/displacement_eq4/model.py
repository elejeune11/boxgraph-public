# Eq. 4 as printed (p. 3), with Lc from Eq. 5. Forces in pN, stiffnesses in pN/nm, lengths in nm.
import math


def run(inputs, settings):
    fa, kp, ks, kc, dc, L, x = (inputs[k] for k in ("fa", "kp", "ks", "kc", "dc", "L", "x"))
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    csch = 1.0 / math.sinh(a)
    coth = math.cosh(a) / math.sinh(a)
    mid = csch * (kp * math.cosh((L - x) / Lc) + ks * math.cosh(x / Lc))
    tail = fa * Lc / (dc * ks * (kp + ks)) * (kp * coth + ks * csch)
    up = fa * Lc / (dc * kp * (kp + ks)) * (kp * x / Lc + mid) + tail
    us = fa * Lc / (dc * ks * (kp + ks)) * (ks * x / Lc - mid) + tail
    return {"up": up, "us": us}


def symbolic():
    import sympy as sp
    fa, kp, ks, kc, dc, L, x = sp.symbols("fa kp ks kc dc L x", positive=True)
    Lc = dc * sp.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    mid = (kp * sp.cosh((L - x) / Lc) + ks * sp.cosh(x / Lc)) / sp.sinh(a)
    tail = fa * Lc / (dc * ks * (kp + ks)) * (kp * sp.cosh(a) / sp.sinh(a) + ks / sp.sinh(a))
    up = fa * Lc / (dc * kp * (kp + ks)) * (kp * x / Lc + mid) + tail
    us = fa * Lc / (dc * ks * (kp + ks)) * (ks * x / Lc - mid) + tail
    return {"up": up, "us": us}
