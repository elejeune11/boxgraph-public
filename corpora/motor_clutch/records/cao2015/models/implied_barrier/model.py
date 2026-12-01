# Delta mu0/kBT = fa dc / (2 kBT) at J = 0 (Eqs. 12-14), fa from Eq. 11, keff(L) from Eqs. 5-7.
# Units: pN, pN/nm, nm, K.
import math

KB = 1.380649e-2  # pN nm / K


def _keff(kp, ks, kc, dc, L):
    Lc = dc * math.sqrt(kp * ks / (kc * (kp + ks)))
    a = L / Lc
    s = -math.expm1(-2.0 * a)
    csch = 2.0 * math.exp(-a) / s
    coth = (1.0 + math.exp(-2.0 * a)) / s
    return dc * (kp + ks) / (Lc * (a + 2.0 * csch + (kp / ks + ks / kp) * coth))


def run(inputs, settings):
    k = _keff(inputs["kp"], inputs["ks"], inputs["kc"], inputs["dc"], inputs["L"])
    fa = inputs["f0"] / (1.0 - inputs["beta"] + inputs["ka"] / k + inputs["ka"] / inputs["kN"])
    return {"dmu0": fa * inputs["dc"] / (2.0 * KB * inputs["T"])}
