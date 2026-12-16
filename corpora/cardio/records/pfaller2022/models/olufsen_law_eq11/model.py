# Eq. 11 (Olufsen) as printed: P = P0 + (4/3)(k1 exp(k2 r0) + k3)(1 - sqrt(S0/S)), in kPa and cm.
import math


def run(inputs, settings):
    stiff = inputs["k1"] * math.exp(inputs["k2"] * inputs["r0"]) + inputs["k3"]
    return {"P": inputs["P0"] + 4.0 / 3.0 * stiff * (1.0 - math.sqrt(inputs["S0"] / inputs["S"]))}


def symbolic():
    import sympy as sp
    k1, k3, r0, S0, S = sp.symbols("k1 k3 r0 S0 S", positive=True)
    k2, P0 = sp.symbols("k2 P0", real=True)
    return {"P": P0 + sp.Rational(4, 3) * (k1 * sp.exp(k2 * r0) + k3) * (1 - sp.sqrt(S0 / S))}
