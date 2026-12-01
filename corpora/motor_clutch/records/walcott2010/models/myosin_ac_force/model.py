# F0 (v0 - v)/(v0 + c v) = bac v  ->  c bac v^2 + (bac v0 + F0) v - F0 v0 = 0, positive root; F = bac v.
# bac from Eq. 2: R [nm] * E [kPa] = 1e-3 pN/nm; bac in pN s/nm, v in nm/s, F in pN.
import math


def _bac(Nac, kbar, R, E, ka, k0d):
    x = 2.0 * math.pi * R * E * 1e-3
    return Nac * kbar * x / (x + 3.0 * kbar) * ka / (k0d * (k0d + ka))


def run(inputs, settings):
    F0, v0, c = inputs["F0"], inputs["v0"], inputs["c"]
    b = _bac(inputs["Nac"], inputs["kbar"], inputs["R"], inputs["E"], inputs["ka"], inputs["k0d"])
    B = b * v0 + F0
    if c == 0:
        v = F0 * v0 / B
    else:
        v = (-B + math.sqrt(B * B + 4.0 * c * b * F0 * v0)) / (2.0 * c * b)
    return {"F": b * v, "v": v}
